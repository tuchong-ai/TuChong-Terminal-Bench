"""Model the handle from its dimensions with a circular sweep and two revolved cuts."""

import sys
from math import cos, pi, radians, sin, tan

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakePolygon,
    BRepBuilderAPI_MakeWire,
)
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Ax1, gp_Ax2, gp_Circ, gp_Dir, gp_Pnt
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer

PITCH = 48
BAR_RADIUS = 5
BEND_RADIUS = 15
HEIGHT = 47
DEPTH = 40
INCLINATION = radians(60)


def make_body():
    radius = BEND_RADIUS
    angle = INCLINATION
    grip_height = HEIGHT - BAR_RADIUS
    grip_depth = DEPTH - 2 * BAR_RADIUS
    inclined_length = (grip_depth - radius * (1 - cos(angle)) - radius * sin(angle)) / sin(angle)
    foot_length = grip_height - radius * sin(angle) - inclined_length * cos(angle) - radius * cos(angle)

    def foot_bend(turn):
        return (0, foot_length + radius * sin(turn), -radius * (1 - cos(turn)))

    _, lower_y, lower_z = foot_bend(angle)
    upper_y = lower_y + inclined_length * cos(angle)
    upper_z = lower_z - inclined_length * sin(angle)

    def grip_bend(turn):
        travel = radius * sin(turn)
        return (radius * (1 - cos(turn)), upper_y + travel * cos(angle), upper_z - travel * sin(angle))

    left = [
        ((0, 0, 0), foot_bend(0)),
        (foot_bend(0), foot_bend(angle / 2), foot_bend(angle)),
        (foot_bend(angle), grip_bend(0)),
        (grip_bend(0), grip_bend(pi / 4), grip_bend(pi / 2)),
    ]
    right = [tuple((PITCH - x, y, z) for x, y, z in reversed(edge)) for edge in reversed(left)]
    segments = [*left, (left[-1][-1], right[0][0]), *right]

    path = BRepBuilderAPI_MakeWire()
    for segment in segments:
        points = [gp_Pnt(*point) for point in segment]
        edge = (
            BRepBuilderAPI_MakeEdge(*points)
            if len(points) == 2
            else BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(*points).Value())
        )
        path.Add(edge.Edge())

    circle = gp_Circ(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), BAR_RADIUS)
    profile = BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(circle).Edge()).Wire()
    face = BRepBuilderAPI_MakeFace(profile).Face()
    return BRepOffsetAPI_MakePipe(path.Wire(), face).Shape()


def blind_hole(x):
    drill_radius = 2.067
    mouth_radius = 2.5
    depth = 15.6
    tip_depth = depth + drill_radius / tan(radians(60))
    profile = BRepBuilderAPI_MakePolygon()
    for radius, height in (
        (0, -1),
        (mouth_radius, -1),
        (mouth_radius, 0),
        (drill_radius, mouth_radius - drill_radius),
        (drill_radius, depth),
        (0, tip_depth),
    ):
        profile.Add(gp_Pnt(x + radius, height, 0))
    profile.Close()
    face = BRepBuilderAPI_MakeFace(profile.Wire()).Face()
    axis = gp_Ax1(gp_Pnt(x, 0, 0), gp_Dir(0, 1, 0))
    return BRepPrimAPI_MakeRevol(face, axis).Shape()


def main(output_path):
    handle = make_body()
    for x in (0, PITCH):
        cut = BRepAlgoAPI_Cut(handle, blind_hole(x))
        if not cut.IsDone():
            raise RuntimeError("Could not form a blind bore")
        handle = cut.Shape()

    writer = STEPControl_Writer()
    if writer.Transfer(handle, STEPControl_AsIs) != IFSelect_RetDone:
        raise RuntimeError("Could not transfer the solid to STEP")
    if writer.Write(output_path) != IFSelect_RetDone:
        raise RuntimeError(f"Could not write {output_path}")


if __name__ == "__main__":
    main(sys.argv[1])
