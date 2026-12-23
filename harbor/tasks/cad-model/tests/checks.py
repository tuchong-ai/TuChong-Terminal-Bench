"""Verify a single STEP solid against the supplier model, independent of its pose."""

import json
import time
from itertools import product
from math import isclose
from pathlib import Path

from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Pnt2d, gp_Trsf, gp_Vec
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_COMPOUND, TopAbs_FACE, TopAbs_IN, TopAbs_OUT, TopAbs_SHELL, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Iterator

OUTPUT = Path("/app/out.step")
REFERENCE = Path(__file__).with_name("reference.step")
LOG_DIR = Path("/logs/verifier")
PROPERTY_TOLERANCE = 0.005
SURFACE_TOLERANCE_MM = 0.20
CLASSIFIER_TOLERANCE_MM = 0.0001


def load_solid(path):
    with path.open("rb") as file:
        if not file.read(128).lstrip().startswith(b"ISO-10303-21;"):
            raise ValueError("Missing the STEP exchange-file header")

    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.TransferRoots():
        raise ValueError("Open CASCADE could not import the STEP file")
    shape = reader.OneShape()
    while shape.ShapeType() == TopAbs_COMPOUND:
        children = TopoDS_Iterator(shape)
        if not children.More():
            raise ValueError("The STEP compound is empty")
        shape = children.Value()
        children.Next()
        if children.More():
            raise ValueError("The STEP file contains multiple shapes")

    if shape.ShapeType() != TopAbs_SOLID or not BRepCheck_Analyzer(shape).IsValid():
        raise ValueError("The STEP file must contain one valid solid")
    shells = TopExp_Explorer(shape, TopAbs_SHELL)
    while shells.More():
        if not BRep_Tool.IsClosed_s(shells.Current()):
            raise ValueError("The solid has an open shell")
        shells.Next()
    return TopoDS.Solid_s(shape)


def mass_properties(shape):
    volume = GProp_GProps()
    area = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, volume, True)
    BRepGProp.SurfaceProperties_s(shape, area)
    principal = volume.PrincipalProperties()
    metrics = {
        "volume": volume.Mass(),
        "surface area": area.Mass(),
        **{f"principal moment {i}": value for i, value in enumerate(sorted(principal.Moments()), 1)},
    }
    frame = gp_Ax3(
        volume.CentreOfMass(),
        gp_Dir(principal.FirstAxisOfInertia()),
        gp_Dir(principal.SecondAxisOfInertia()),
    )
    return metrics, frame


def state_at(classifier, point):
    classifier.Perform(point, CLASSIFIER_TOLERANCE_MM)
    return classifier.State()


def surface_probes(reference):
    """Sample material and air on opposite sides of the reference's trimmed faces."""
    classifier = BRepClass3d_SolidClassifier(reference)
    faces = TopExp_Explorer(reference, TopAbs_FACE)
    probes = []
    while faces.More():
        face = TopoDS.Face_s(faces.Current())
        surface = BRepAdaptor_Surface(face)
        for i, j in product(range(8), range(8)):
            u = surface.FirstUParameter() + (i + 0.5) / 8 * (surface.LastUParameter() - surface.FirstUParameter())
            v = surface.FirstVParameter() + (j + 0.5) / 8 * (surface.LastVParameter() - surface.FirstVParameter())
            if BRepClass_FaceClassifier(face, gp_Pnt2d(u, v), 1e-6).State() != TopAbs_IN:
                continue
            point, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
            surface.D1(u, v, point, du, dv)
            normal = du.Crossed(dv)
            if normal.Magnitude() < 1e-9:
                continue
            offset = normal.Normalized().Multiplied(SURFACE_TOLERANCE_MM)
            pair = (point.Translated(offset), point.Translated(offset.Reversed()))
            states = [state_at(classifier, sample) for sample in pair]
            if set(states) == {TopAbs_IN, TopAbs_OUT}:
                probes.extend(zip(pair, states))
        faces.Next()
    if not probes:
        raise RuntimeError("No usable surface samples in the reference model")
    return probes


def bore_probes(reference):
    """Gauge the entrance, pilot wall and tip at each foot in the supplier frame."""
    classifier = BRepClass3d_SolidClassifier(reference)
    probes = []
    for foot_x in (0, 48):
        for radius, depth in (
            (2.20, 0.05), (2.60, 0.10),  # Entry chamfer.
            (1.97, 8.00), (2.17, 8.00),  # Pilot bore and surrounding steel.
            (1.00, 15.50), (1.00, 16.40),  # Cylindrical wall to cone transition.
            (0.00, 16.65), (0.00, 16.95),  # Conical tip and material beyond it.
        ):
            for dx, dz in {(radius, 0), (-radius, 0), (0, radius), (0, -radius)}:
                point = gp_Pnt(foot_x + dx, depth, dz)
                probes.append((point, state_at(classifier, point)))
    return probes


def matches_shape(solid, frame, reference, reference_frame):
    classifier = BRepClass3d_SolidClassifier(solid)
    probes = bore_probes(reference) + surface_probes(reference)
    # Inertia axes have arbitrary signs. Try each right-handed orientation.
    for z_sign, x_sign in product((1, -1), repeat=2):
        z = frame.Direction() if z_sign == 1 else frame.Direction().Reversed()
        x = frame.XDirection() if x_sign == 1 else frame.XDirection().Reversed()
        target = gp_Ax3(frame.Location(), z, x)
        transform = gp_Trsf()
        transform.SetDisplacement(reference_frame, target)
        if all(
            state_at(classifier, point.Transformed(transform)) == expected
            for point, expected in probes
        ):
            return True
    return False


def grade(path, reference):
    try:
        solid = load_solid(path)
    except (OSError, ValueError, RuntimeError) as exc:
        return [("valid STEP solid", False, str(exc))]

    checks = [("valid STEP solid", True, "Imported one closed solid")]
    expected, reference_frame = mass_properties(reference)
    try:
        actual, frame = mass_properties(solid)
    except (ValueError, RuntimeError) as exc:
        return checks + [("mass properties", False, str(exc))]

    for name, target in expected.items():
        passed = isclose(actual[name], target, rel_tol=PROPERTY_TOLERANCE)
        checks.append((name, passed, f"Measured {actual[name]:.6g}, reference {target:.6g}"))
    if all(passed for _, passed, _ in checks):
        try:
            matched = matches_shape(solid, frame, reference, reference_frame)
        except (ValueError, RuntimeError) as exc:
            checks.append(("geometry and blind bores", False, str(exc)))
        else:
            message = "Surface and bore samples match" if matched else "Surface or blind-bore geometry differs"
            checks.append(("geometry and blind bores", matched, message))
    return checks


def main():
    started = time.time_ns() // 1_000_000
    checks = grade(OUTPUT, load_solid(REFERENCE))
    passed = sum(passed for _, passed, _ in checks)
    report = {
        "results": {
            "tool": {"name": "cad-bench"},
            "summary": {
                "tests": len(checks),
                "passed": passed,
                "failed": len(checks) - passed,
                "pending": 0,
                "skipped": 0,
                "other": 0,
                "start": started,
                "stop": time.time_ns() // 1_000_000,
            },
            "tests": [
                {"name": name, "status": "passed" if ok else "failed", "duration": 0, "message": message}
                for name, ok, message in checks
            ],
        }
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    (LOG_DIR / "ctrf.json").write_text(json.dumps(report, indent=2) + "\n")
    (LOG_DIR / "reward.txt").write_text(f"{int(passed == len(checks))}\n")


if __name__ == "__main__":
    main()
