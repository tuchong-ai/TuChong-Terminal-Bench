<div align="center">

# TuChong-Terminal-Bench

**A benchmark dataset for evaluating terminal agents through executable tasks, with reproducible Docker environments and verifiable outcomes**

**面向终端智能体的可执行任务评测基准：Docker 环境可复现、任务结果可验证**

[![Tasks](https://img.shields.io/badge/Public_Release-3_Tasks-3B82F6?style=flat-square)](#task-coverage--任务覆盖)
[![Categories](https://img.shields.io/badge/Categories-CAD_%C2%B7_Layout_%C2%B7_Video-10B981?style=flat-square)](#task-coverage--任务覆盖)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-46_Fixed-8B5CF6?style=flat-square)](#quality--evaluation--质量与评测)
[![Trajectories](https://img.shields.io/badge/Trajectories-Not_In_This_Release-6B7280?style=flat-square)](#trajectories--执行轨迹)
[![Reference Runs](https://img.shields.io/badge/Oracle_%C2%B7_NOP-3%2F3_%C2%B7_3%2F3-F59E0B?style=flat-square)](#quality--evaluation--质量与评测)
[![Verifier Matrix](https://img.shields.io/badge/Verifier_Matrix-41_of_42_Declared-EAB308?style=flat-square)](#quality--evaluation--质量与评测)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#reproducibility--可复现性)
[![Release](https://img.shields.io/badge/Release-v1.0.0-3F3F46?style=flat-square)](https://github.com/tuchong-ai/TuChong-Terminal-Bench/releases/tag/v1.0.0)
[![Access](https://img.shields.io/badge/Access-Public_Release_%C2%B7_Demo_License-EF4444?style=flat-square)](#data-access--数据获取)

<p>
  <a href="#dataset-overview--数据集概览">Overview</a> ·
  <a href="#public-release--公开发布">Public Release</a> ·
  <a href="#task-coverage--任务覆盖">Tasks</a> ·
  <a href="#dataset-statistics--数据集统计">Statistics</a> ·
  <a href="#trajectories--执行轨迹">Trajectories</a> ·
  <a href="#repository-layout--仓库结构">Layout</a> ·
  <a href="#quick-start--快速上手">Quick Start</a> ·
  <a href="#task-format--任务格式">Task Format</a> ·
  <a href="#quality--evaluation--质量与评测">Quality</a> ·
  <a href="#data-access--数据获取">Data Access</a> ·
  <a href="#license--citation--许可与引用">License</a> ·
  <a href="#contact--联系方式">Contact</a>
</p>

</div>

---

## Dataset Overview · 数据集概览

**TuChong-Terminal-Bench** evaluates terminal agents — models that complete professional tasks by working in a shell — on executable jobs with objectively checkable deliverables: a STEP CAD model reconstructed from an engineering drawing, a promotion long-image layout described as a scene file, and a composited video. Every task is a self-contained **Harbor-native** package with a Docker environment built from digest-pinned bases, an exact agent-facing instruction, a programmatic Oracle reference solution, and a deterministic verifier that judges only the collected deliverable. Task content, environments, verifiers and scoring logic are published as delivered, with two owner-approved corrections in `cad-model` (noted below).

**图虫 TuChong-Terminal-Bench** 面向终端智能体（通过命令行完成专业任务的模型）：任务是可执行的，交付物可被客观检查——从工程图纸重建的 STEP 三维模型、以场景文件描述的电商长图排版、以及一支合成视频。每个任务都是自包含的 **Harbor 原生** 任务包：由摘要固定的基础镜像构建的 Docker 环境、面向智能体的原始指令、程序化的 Oracle 参考解，以及只对收集到的交付物判分的确定性验证器。任务内容、环境、验证器与判分逻辑均按交付版本公开（`cad-model` 有两处经任务负责人批准的修正，见下方说明）。

This repository hosts the **public release (`v1.0.0`)**: all **3 tasks** in 3 categories, with **46 fixed verifier checks** in total. Every task was validated with Harbor Oracle and NOP reference runs (3/3 Oracle `1.0`, 3/3 NOP `0.0`) and a verifier mutation matrix (41 of 42 declared cases match their expectation; the one mismatch is disclosed). The release contains **no agent trajectories** and assigns **no difficulty labels**. The public release data is free for non-commercial academic research and evaluation; commercial use requires a separate written license — see [Data Access](#data-access--数据获取).

本仓库发布 **正式公开版本（`v1.0.0`）**：全部 **3 个任务**，覆盖 3 个类别，共 **46 项固定验证检查**。每个任务均通过 Harbor Oracle 与 NOP 参考运行（3/3 Oracle `1.0`、3/3 NOP `0.0`）和验证器变异矩阵（42 个声明用例中 41 个符合预期，唯一不符的一例已如实披露）。本版本**不含智能体轨迹**，也**不设难度标签**。公开版本数据免费供非商业学术研究与评估使用；商业用途需另行书面授权，详见 [Data Access · 数据获取](#data-access--数据获取)。

TuChong-Terminal-Bench is the third public benchmark of Tuchong AI Lab, alongside [TuChong-SWE-bench-Multilingual](https://github.com/tuchong-ai/TuChong-SWE-bench-Multilingual) and [TuChong-OSWorld](https://github.com/tuchong-ai/TuChong-OSWorld), and follows the same packaging, documentation and release standard. Tasks use the Harbor task format (Harbor is the framework behind Terminal-Bench 2.0).

TuChong-Terminal-Bench 是图虫 AI 实验室公开的第三个 Benchmark，与 [TuChong-SWE-bench-Multilingual](https://github.com/tuchong-ai/TuChong-SWE-bench-Multilingual)、[TuChong-OSWorld](https://github.com/tuchong-ai/TuChong-OSWorld) 采用同一套打包、文档与发布标准。任务采用 Harbor 任务格式（Harbor 是 Terminal-Bench 2.0 所使用的框架）。

> **Release line.** `v1.0.0` is the first public release. Task files are shipped as delivered, with two owner-approved edits in `cad-model` that keep its instruction and environment consistent (see [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)); each task directory gained a `README.md` and a `task_spec.md`, which Harbor does not read to run a task (`README.md` is only covered by Harbor's package content hash). See [`CHANGELOG.md`](CHANGELOG.md).
>
> **版本说明。** `v1.0.0` 为首个公开版本。任务文件按交付原样公开，仅 `cad-model` 有两处经任务负责人批准的修改，用于保持其指令与环境一致（见 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)）；每个任务目录新增了 `README.md` 与 `task_spec.md`，Harbor 运行任务时不读取它们（`README.md` 仅计入 Harbor 的包内容哈希）。详见 [`CHANGELOG.md`](CHANGELOG.md)。

---

## Public Release · 公开发布

- **What is public:** all three tasks as Harbor-native packages, their Docker
  environment definitions and inputs, Oracle reference solutions, verifiers and their
  configuration, dataset indexes and digests, validation evidence, and build and
  verification tooling.
- **What is not public:** agent trajectories (none are included in this release),
  internal evaluation infrastructure, and custom datasets or services. Commercial use of
  the public data requires a separate written license — see [Data Access](#data-access--数据获取).
- **Nothing was simplified:** instructions, environments, inputs, verifiers and scoring
  logic are the delivered task packages, apart from two owner-approved edits in
  `cad-model` that keep its delivered instruction and environment consistent. Other known
  imperfections in the packages are disclosed rather than edited — see [Quality & Evaluation](#quality--evaluation--质量与评测).

本仓库发布全部 **3 个任务**的 Harbor 原生任务包、Docker 环境定义与输入素材、Oracle 参考解、验证器及其配置、数据集索引与摘要、验证证据以及构建与校验工具。智能体轨迹（本版不含）、内部评测基础设施及定制数据服务不在本仓库内；商业用途需另行书面授权。任务的指令、环境、素材、验证器与判分逻辑即交付的任务包，仅 `cad-model` 有两处经任务负责人批准的修改，用于保持其指令与环境一致；其余已知的不完善之处以披露方式说明。

---

## Task Coverage · 任务覆盖

| Task ID | Task · 任务 | Category · 类别 | Instruction | Environment · 环境 | Difficulty¹ | Verifier | Oracle / NOP |
|---|---|---|---|---|---|---|---|
| `cad-model` | Angled Pull Handle Reconstruction · 角形拉手三维重建 | `cad-modeling` · 三维建模 | English | Python 3.12 + OpenCASCADE 7.9.3 · 2 CPU / 4 GB | — | 7 checks | 1.0 / 0.0 |
| `618-beauty` | 618 Beauty Promo Long-Image Layout · 618 年中美妆大促长图排版 | `graphic-design` · 平面设计 | 中文 | Python 3.12 + Pillow + NumPy · 2 CPU / 2 GB | — | 28 checks | 1.0 / 0.0 |
| `phone-ad-screen-replacement` | Phone Ad Screen Replacement · 手机广告换屏合成 | `video-editing` · 视频剪辑 | 中文 | Python 3.12 + FFmpeg 7.1 + OpenCV 4.12 · 4 CPU / 8 GB | — | 11 checks | 1.0 / 0.0 |

> ¹ This release assigns **no difficulty labels**: the task packages declare none and no difficulty calibration has been run — see [Difficulty Calibration Disclosure](#difficulty-calibration-disclosure--难度校准披露).
>
> ¹ 本版本**不设难度标签**：任务包未声明难度，也未进行难度校准——详见[难度校准披露](#difficulty-calibration-disclosure--难度校准披露)。
>
> The `graphic-design` category is a curator-assigned label; the other two come from task metadata (`Hardware / CAD` and `video-editing`).
>
> `graphic-design` 类别为数据集编者标注；另两个类别来自任务元数据（`Hardware / CAD` 与 `video-editing`）。

**Task highlights · 任务要点**

- **`cad-model` — Angled Pull Handle Reconstruction.** Read the engineering drawing of part P1CA-10-48 (front, mounting-face and right views, an enlarged section and 3D renders; labels in Chinese) and model it as one closed solid in millimetres: Ø10 mm round bar, 48 mm between the mounting axes, R15 bends with tangent transitions, 60° legs, and one blind M5 pilot bore (Ø4.134 mm, 15.6 mm deep, 120° drill point, 45° entry chamfer) in each foot. Export a STEP file; any rigid placement is accepted.
- **`618-beauty` — 618 Beauty Promo Long-Image Layout.** Compose an 800 × 1600 px vertical promotion long image for a beauty sale as a scene JSON using 22 supplied assets: all 19 required elements exactly once and above their minimum size, with coupon value–threshold and product image–name–price pairs placed within fixed distances and closer to their own partner than to any other.
- **`phone-ad-screen-replacement` — Phone Ad Screen Replacement.** Track the green-screen monitor in a 4096 × 2160 office shot frame by frame, composite the supplied phone ad into it in perspective, keep the rest of the scene unchanged, carry the ad's synchronized original audio, and deliver a 4096 × 2160 H.264 / AAC MP4 of 9.05–9.25 s.

---

## Dataset Statistics · 数据集统计

| Metric · 指标 | Public Release (this repository) · 公开版本 |
|---|---:|
| Tasks · 任务数 | 3 |
| Categories · 类别 | 3 (`cad-modeling`, `graphic-design`, `video-editing`) |
| Fixed verifier checks · 固定验证检查 | 46 (7 / 28 / 11) |
| Instruction languages · 指令语言 | English ×1, Chinese ×2 |
| Verifier mutation matrix · 验证器变异矩阵 | 42 declared cases, 41 matched (16/16 · 12/12 · 13/14); 2 probes |
| Agent trajectories · 智能体轨迹 | 0 (not included in this release) |
| Difficulty labels · 难度标签 | none (not calibrated) |
| Docker images · 镜像 | 3 (`linux/arm64`); image archive 540,919,104 bytes (≈516 MiB) |
| Verified runtime architecture · 已验证架构 | `linux/arm64` |
| Task package versions · 任务包版本 | `1.0.0` / `1.0.0` / `0.1.0` |
| License · 许可 | Public Dataset License (non-commercial academic research/evaluation; commercial by written license) |

The figures in this table are derived by `tools/build_release.py` from the repository and the validation evidence into `bundle.json` and `INDEX.jsonl`, and `tools/verify_dataset.py` fails if this table disagrees with them.

本表数字由 `tools/build_release.py` 基于仓库内容与验证证据计算并写入 `bundle.json` / `INDEX.jsonl`；`tools/verify_dataset.py` 在本表与它们不一致时报错。

Per-task metadata, digests and Oracle/NOP results are in [`INDEX.jsonl`](INDEX.jsonl); the machine-readable bundle manifest is [`bundle.json`](bundle.json).

逐任务元数据、摘要哈希与 Oracle/NOP 结果见 [`INDEX.jsonl`](INDEX.jsonl)；机器可读清单见 [`bundle.json`](bundle.json)。

---

## Trajectories · 执行轨迹

**This release contains no agent trajectories.** No model was run against the tasks for `v1.0.0`, and the repository therefore publishes no rollouts, screenshots or success rates. What it does contain:

- `solution/solve.sh` in each task — a programmatic Oracle reference solution that proves the task is solvable and that its verifier accepts a correct result. It is not a model trajectory.
- `docs/validation/` — Harbor Oracle and NOP trial summaries and verifier matrix results.

Do not describe this dataset as including trajectories. If a later release adds them, the format will be documented in `docs/` and listed in `CHANGELOG.md`.

**本版本不含智能体轨迹。** `v1.0.0` 未使用任何模型运行任务，因此不发布任何 rollout、截图或成功率。仓库包含的是：每个任务中的程序化 Oracle 参考解 `solution/solve.sh`（用于证明任务可解、验证器接受正确结果，并非模型轨迹），以及 `docs/validation/` 下的 Harbor Oracle/NOP 试跑摘要与验证器矩阵结果。

---

## Repository Layout · 仓库结构

```text
TuChong-Terminal-Bench/
├── README.md                     # This file · 本文件
├── README.zh-CN.md               # Chinese README · 中文说明
├── LICENSE                       # Public dataset license · 数据许可
├── NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # Citation metadata · 引用元数据
├── CHANGELOG.md                  # Release history · 发布记录
├── DATA_CARD.md                  # Data card (canonical, EN) · 数据卡（英文原版）
├── DATA_CARD.zh-CN.md            # Data card (Chinese) · 数据卡中文译本
├── INDEX.jsonl                   # Task index (3 entries) · 任务索引
├── bundle.json                   # Machine-readable bundle manifest · 数据包清单
├── CHECKSUMS.sha256              # SHA-256 checksums · 校验和
├── assets/                       # Repository assets · 仓库资源
├── tools/
│   ├── build_release.py          # Regenerate indexes, manifests, checksums · 生成索引/清单/校验和
│   ├── build_image_archive.py    # Pack the task images into the Release archive · 打包镜像
│   ├── build_oneshot.py          # Build the one-shot Release archive · 打包一站式完整包
│   ├── verify_dataset.py         # Integrity verification · 完整性校验
│   ├── reference_runs.py         # Harbor lint + Oracle + NOP with evidence · 参考运行与证据采集
│   └── verifier_matrix/          # Verifier mutation matrices · 验证器变异矩阵
├── docs/
│   ├── TASK_FORMAT.md            # Task package format · 任务格式
│   ├── HARBOR_FORMAT.md          # Harbor-native format · Harbor 格式
│   ├── VERIFIER_SPEC.md          # Verifier specification · 验证器规格
│   ├── ENVIRONMENT_BUILD.md      # Images, build contract, architecture · 环境构建
│   ├── DIFFICULTY_CALIBRATION.md # Calibration status and design · 难度校准
│   ├── KNOWN_LIMITATIONS.md      # Disclosures · 已知局限
│   ├── RELEASE_REPORT.md         # Release report · 发布报告
│   └── validation/               # Reference-run and matrix evidence · 参考运行与矩阵证据
├── images/
│   ├── images.jsonl              # Image manifest · 镜像清单
│   ├── README.md
│   └── TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst   # ← download from Releases · 需从 Release 下载
└── harbor/                       # Harbor-native package · Harbor 原生包
    ├── README.md
    ├── build.sh                  # Build the three task images · 构建脚本
    ├── dataset.toml              # Dataset manifest with task-tree digests
    └── tasks/
        ├── cad-model/
        ├── 618-beauty/
        └── phone-ad-screen-replacement/
```

The prebuilt Docker image archive is **not** committed to Git; it is published as a GitHub Release asset — see [Quick Start](#quick-start--快速上手).

预构建 Docker 镜像归档不入 Git，作为 GitHub Release 资产发布，详见 [Quick Start · 快速上手](#quick-start--快速上手)。

> **Internal identifiers.** Some file, module and environment-variable names in the task packages carry identifiers from the authors' pipeline: `l2d_scene.py` and "Layer2Design" (`618-beauty`), the `L2D_VISUAL_JUDGE*` variables (`618-beauty`), and the `cad-bench` tool name in a verifier report (`cad-model`). They are identifiers from the authors' pipeline, have no effect on how the tasks run, and are disclosed rather than renamed (the provenance of the `cad-model` package is listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).
>
> **内部标识说明。** 任务包中部分文件名、模块名与环境变量名带有作者流水线的内部标识：`l2d_scene.py` 与 "Layer2Design"（`618-beauty`）、`L2D_VISUAL_JUDGE*` 变量（`618-beauty`）、以及验证器报告中的 `cad-bench` 工具名（`cad-model`）。这些标识不影响任务运行；发布时选择披露而非改名（`cad-model` 任务包的来源问题列于 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。

---

## Quick Start · 快速上手

**Requirements · 环境要求**

- Docker Engine able to run **`linux/arm64`** images (the verified architecture; native x86_64 is NOT VERIFIED), ~5 GB free disk when loading the image archive (≈2.0 GB of image layers plus the decompressed tar).
- [Harbor](https://github.com/harbor-framework/harbor) `0.31.0` (tested; requires Python ≥ 3.12). Harbor `0.27.0` was also verified with identical results.
- Python ≥ 3.11 on the host for `tools/verify_dataset.py` and `tools/build_release.py`.
- `git`, `curl` or `gh`, and `zstd` for downloading and unpacking the image archive.
- Network access on a cold build from source (Docker Hub, `deb.debian.org`, `pypi.org`).

**环境要求**：能运行 `linux/arm64` 镜像的 Docker（已验证架构；原生 x86_64 **未经验证**），加载镜像包时约需 5 GB 空闲磁盘（≈2.0 GB 镜像层加上解压后的 tar）；Harbor `0.31.0`（已测试，需 Python ≥ 3.12；`0.27.0` 亦已验证，结果一致）；宿主机 Python ≥ 3.11 用于校验脚本；`git`、`curl` 或 `gh`、`zstd` 用于下载与解压镜像包；从源码冷构建镜像时需联网（Docker Hub、`deb.debian.org`、`pypi.org`）。

**Release assets · Release 资产** (`v1.0.0`)

| Asset | Size | SHA-256 |
|---|---|---|
| `TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst` — prebuilt arm64 images (3 tasks) | 540,919,104 bytes (≈516 MiB) | `7d8b5c78253ac498b9c83f94024a2aea06d731ba515315010839bc10d7f83ce7` |
| `TuChong-Terminal-Bench-v1.0.0.tar.zst` — one-shot repository + images | see Release notes | see Release notes |

```bash
# Install the tested Harbor release · 安装已测试的 Harbor 版本
uv tool install harbor==0.31.0 --python 3.12      # or, in any Python >= 3.12 environment: pip install harbor==0.31.0
harbor --version                                  # 0.31.0
```

```bash
# 1) Clone this repository · 克隆仓库
git clone https://github.com/tuchong-ai/TuChong-Terminal-Bench.git
cd TuChong-Terminal-Bench

# 2) Download the prebuilt arm64 image archive into images/ · 下载预构建镜像包
gh release download v1.0.0 \
  -R tuchong-ai/TuChong-Terminal-Bench \
  -O images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst \
  TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst
# or · 或
curl -L -o images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-Terminal-Bench/releases/download/v1.0.0/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst

# 3) Verify integrity · 校验完整性
shasum -a 256 -c CHECKSUMS.sha256        # every checksummed file reports OK · 全部文件 OK
python3 tools/verify_dataset.py .        # structure, digests, evidence, checksums

# 4) Load the three Docker images · 加载三个镜像
zstd -d images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst -o /tmp/tuchong-terminal-bench-images.tar
docker load -i /tmp/tuchong-terminal-bench-images.tar && rm /tmp/tuchong-terminal-bench-images.tar

# 5) Harbor reference runs · Harbor 参考运行
harbor lint harbor/tasks/cad-model
harbor run -p harbor/tasks/cad-model -a oracle --job-name demo_oracle_cad --yes
harbor run -p harbor/tasks/cad-model -a nop    --job-name demo_nop_cad    --yes
# Expected: oracle reward 1.0 (7/7 checks), nop reward 0.0
# Repeat for harbor/tasks/618-beauty (28 checks) and harbor/tasks/phone-ad-screen-replacement (11 checks)

# 6) Run your own agent · 运行你自己的智能体
harbor run -p harbor/tasks/cad-model -a <your-agent> -m <your-model> --job-name demo_agent_cad --yes

# 7) Optional: re-run the verifier matrices · 可选：重跑验证器变异矩阵
python3 tools/verifier_matrix/run_matrix.py --task cad-model
```

Loading the image archive is optional. The task packages do not reference image tags, so Harbor builds each task image from `environment/Dockerfile` itself; the archive makes the exact validated layers available locally and lets you inspect or run them (`docker run --rm -it tuchong-terminal-bench/cad-model:v1.0.0 bash`), or rebuild offline after a cold build has populated the cache.

加载镜像包为可选步骤。任务包不引用镜像标签，Harbor 会自行依据 `environment/Dockerfile` 构建任务镜像；镜像包的作用是让经过验证的镜像层在本地可用，便于检视或直接运行（`docker run --rm -it tuchong-terminal-bench/cad-model:v1.0.0 bash`）。

**One-shot archive · 一站式完整包**: `TuChong-Terminal-Bench-v1.0.0.tar.zst` (Release asset) contains this repository at tag `v1.0.0` plus the image archive, so after extraction `shasum -a 256 -c CHECKSUMS.sha256` verifies every checksummed file without further downloads. (`README*`, `LICENSE`, `CITATION.cff`, `.gitignore`, the top-level `assets/` directory, and `CHECKSUMS.sha256` itself are excluded from checksum coverage by design; see `tools/verify_dataset.py`.)

**一站式压缩包** `TuChong-Terminal-Bench-v1.0.0.tar.zst`（Release 资产）包含本仓库 `v1.0.0` 全部内容及镜像归档，解压后无需额外下载，即可通过 `shasum -a 256 -c CHECKSUMS.sha256` 校验全部文件。（`README*`、`LICENSE`、`CITATION.cff`、`.gitignore`、顶层 `assets/` 目录与 `CHECKSUMS.sha256` 自身按设计不纳入校验覆盖范围，详见 `tools/verify_dataset.py`。）

---

## Task Format · 任务格式

Each task is a self-contained package under `harbor/tasks/<task_id>/`:

| Path | Role |
|---|---|
| `instruction.md` | Exact agent-facing prompt (English or Chinese, as authored). |
| `task.toml` | Harbor config: package name and version, metadata, artifacts, timeouts, resources, `environment_mode = "separate"`. |
| `task_spec.md` | Goal, required outcomes, environment, verifier overview. |
| `environment/Dockerfile` | Task image built from a digest-pinned `python:3.12` base. |
| `environment/…` | Task inputs: drawing, assets and scene runtime, or source media. |
| `solution/solve.sh` | Programmatic Oracle reference solution (not an agent run). |
| `tests/test.sh` | Harbor verifier entry point; runs the verifier and writes `/logs/verifier/reward.*`. |
| `tests/Dockerfile` | Dedicated verifier image (only `cad-model`); the other verifiers reuse a fresh copy of the task image. |

Artifacts are collected from absolute paths declared in `task.toml[artifacts]` and verified in a separate container. Full details and digests: [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) and [`INDEX.jsonl`](INDEX.jsonl).

---

## Harbor Format · Harbor 格式

The `harbor/` directory is a Harbor-native dataset:

```bash
cd harbor && bash build.sh        # build the three task images (or docker load the Release archive)
python3 tools/build_image_archive.py   # rebuild the Release image archive from them

harbor lint harbor/tasks/cad-model
harbor run -p harbor/tasks/cad-model -a oracle --job-name demo_oracle_cad --yes
harbor run -p harbor/tasks/cad-model -a nop    --job-name demo_nop_cad    --yes
```

- Task schema `1.4`; tested with Harbor `0.31.0` and verified with `0.27.0`.
- `[verifier] environment_mode = "separate"` — the verifier runs in a fresh container against collected artifacts.
- The tasks do not set `[environment].docker_image`; Harbor builds from `environment/Dockerfile` and removes the image it built when the trial ends.
- `harbor/dataset.toml` lists all three tasks with task-tree digests equal to Harbor's package content hash.

See [`harbor/README.md`](harbor/README.md) and [`docs/HARBOR_FORMAT.md`](docs/HARBOR_FORMAT.md).

---

## Quality & Evaluation · 质量与评测

| Gate · 门禁 | Result · 结果 |
|---|---|
| Fixed-checklist verifiers | 46 checks across 3 tasks (7 / 28 / 11); reward 1.0 iff all pass; missing artifacts fail closed |
| Harbor lint | 3/3 pass |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0 (all checks), 3/3 NOP = 0.0; 0 errored trials |
| Verifier mutation matrix | 41/42 declared cases match their expectation (`cad-model` 16/16, `618-beauty` 12/12, `phone-ad-screen-replacement` 13/14); 2 probes recorded |
| Task digests | `harbor/dataset.toml` digests equal Harbor's package content hash for all three tasks |
| Dataset integrity | `tools/verify_dataset.py` ALL PASS; `CHECKSUMS.sha256` covers every payload file and the image archive (metadata docs excluded by design) |
| Security / license scan | No credentials, host paths, or internal URLs in text files; third-party runtime and asset notices in `THIRD_PARTY_NOTICES.md` |

**Verifier design.** Every verifier has a fixed list of checks and a binary reward. `cad-model` compares the submitted solid with a reference solid on five mass properties and on pose-independent surface and bore probes. `618-beauty` checks that 19 elements are present once each, large enough, unobscured and next to the right partner. `phone-ad-screen-replacement` checks the delivery specification, the composited picture and the audio. Full specification: [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md).

**Disclosed verifier limits.** The mutation matrix found one false pass and one scope limit, both inherited from the delivered verifiers and left unchanged:

- `phone-ad-screen-replacement`: an output whose audio track starts 0.5 s late in the container receives `reward = 1.0`, although players render the audio late (a sample-level delay is rejected).
- `618-beauty`: the automated verifier does not judge design quality — a bare three-column layout near minimum sizes receives `reward = 1.0`.

All disclosures, including the two owner-approved edits to the delivered `cad-model` package and unrestricted agent network access, are in [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md). Full methodology: [`DATA_CARD.md`](DATA_CARD.md).

---

## Reproducibility · 可复现性

- **Pinned bases:** `python:3.12-slim@sha256:2f17fc04…`, `python:3.12.14-slim-trixie@sha256:2f17fc04…` and `python:3.12-slim-bookworm@sha256:44cf1793…`; exact versions for every package installed with `pip`. apt packages and the transitive dependencies of `harbor-rewardkit` are not pinned.
- **Stateless initial state:** all inputs are baked into the image at build time; `phone-ad-screen-replacement` checks its media against `inputs.sha256` during the build. No randomness in environments, Oracle solutions or verifiers.
- **Pinned images:** the prebuilt arm64 images are a Release asset with SHA-256 recorded in `CHECKSUMS.sha256`; `images/images.jsonl` records image IDs and sizes.
- **Digests:** `INDEX.jsonl` records instruction, environment, tests, solution and task-tree SHA-256 hashes; `harbor/dataset.toml` records task-tree digests; every payload file is covered by `CHECKSUMS.sha256`.
- **Evidence:** reference-run and matrix results are recorded under `docs/validation/` and regenerated by `tools/reference_runs.py` and `tools/verifier_matrix/run_matrix.py`.
- **Self-check:** `python3 tools/verify_dataset.py .` verifies the bundle, index, digests, evidence and checksums; `python3 tools/build_release.py --check` proves the generated files were not hand-edited.
- **Reference runs:** Oracle 1.0 / NOP 0.0 for all three tasks on Harbor `0.31.0` and `0.27.0`.
- **Architecture:** runtime verification was performed on native `linux/arm64`. Native `x86_64` is **NOT VERIFIED** — see [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md).

---

## Data Access · 数据获取

The public release data in this repository — all three task packages and the validation
evidence — is **free for non-commercial academic research and evaluation** under the
repository [`LICENSE`](LICENSE). Commercial use, internal business evaluation,
redistribution, and custom dataset services require a separate written license from
Tuchong AI Lab.

本仓库公开版本数据（全部三个任务包与验证证据）按仓库 [`LICENSE`](LICENSE) 免费供**非商业学术研究与评估**使用；商业用途、企业内部评测、再分发与定制数据服务需另行取得图虫 AI 实验室的书面授权。

| Tier · 数据层级 | Academic Research · 学术研究 | Commercial Use · 商业用途 |
|---|---|---|
| **Public Release** · 公开版本 | Free download under the repository LICENSE · 按许可免费下载 | Contact us for a commercial license · 联系获取商业授权 |
| **Custom Dataset / Services** · 定制数据与服务 | Separate quote · 单独沟通 | Separate commercial quote · 定制商业报价 |

**Commercial and custom services · 商业与定制服务**

- Commercial licensing for the public task packages.
- Custom task authoring, additional scenarios, private evaluation environments, and
  adaptation to customer agent harnesses.
- Public release data includes all three tasks; internal evaluation infrastructure and
  custom datasets are not included in this repository.

**To apply · 申请方式**: email your name, institution, role, intended use
(academic / commercial), and target dataset. The team will reply with license terms and
pricing. See [Contact](#contact--联系方式).

---

## Difficulty Calibration Disclosure · 难度校准披露

**Difficulty labels: NONE. Calibration: NOT RUN.**

The task packages declare no difficulty and this release assigns none. No model was
evaluated, so there is no pass-rate data of any kind. Oracle / NOP reference runs prove
solvability and verifier behaviour, not difficulty; the number of verifier checks describes
verifier structure, not difficulty. Do not use this release for leaderboard ranking or
calibrated-difference claims. The design of a future calibration campaign is documented in
[`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md).

**本版本不设难度标签，未进行难度校准。** 未使用任何模型评测，没有任何通过率数据；Oracle/NOP 参考运行只证明任务可解与验证器行为，不代表难度。不应将本版本用于排行榜或难度比较。

---

## License & Citation · 许可与引用

- Public release data in this repository is licensed for **non-commercial
  academic research and evaluation** — free to use, **no redistribution or
  re-release**, **citation required**; commercial use requires a written
  license. See [`LICENSE`](LICENSE).
- 公开版本数据仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- Task content, verifiers, environment definitions and documentation are proprietary works of Tuchong AI Lab. Third-party runtime software (Debian packages, Python, OpenCASCADE bindings, Pillow, NumPy, OpenCV, FFmpeg, Reward Kit and its dependencies) remains under its own licenses; the FFmpeg binaries are built with GPL-licensed components. The task input media are lab-produced or licensed for redistribution, as confirmed by Tuchong AI Lab — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- 任务内容、验证器、环境定义与文档为图虫 AI 实验室专有；第三方运行时软件（Debian 软件包、Python、OpenCASCADE 绑定、Pillow、NumPy、OpenCV、FFmpeg 及 Reward Kit 依赖）保留其各自许可，其中 FFmpeg 二进制包含 GPL 授权组件。任务输入素材为实验室自制或已获再分发授权（图虫 AI 实验室已确认），见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- The upstream Harbor framework is external Apache-2.0 software and is not vendored in this repository.

If this dataset supports your research, please cite:

如本数据集对你的研究有帮助，请引用：

```bibtex
@misc{tuchong-terminal-bench-2026,
  author       = {Tuchong AI Lab},
  title        = {TuChong-Terminal-Bench v1.0.0: Public Release},
  year         = {2026},
  howpublished = {\url{https://github.com/tuchong-ai/TuChong-Terminal-Bench}},
  note         = {Public release v1.0.0: 3 Harbor-native terminal-agent tasks with reproducible Docker environments, deterministic verifiers, Oracle/NOP reference runs and verifier mutation matrices; no difficulty labels, no agent trajectories}
}
```

---

## Contact · 联系方式

| Channel · 渠道 | Contact · 联系方式 |
|---|---|
| 📧 **Email · 邮箱** | <a href="mailto:&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;">&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;</a> |
| 🌐 **AIGC Data Platform · 数据平台** | [stock.tuchong.com/landing-page/aigc](https://stock.tuchong.com/landing-page/aigc?source=tc_pc_home) |
| 🏢 **Organization · 组织** | [github.com/tuchong-ai](https://github.com/tuchong-ai) |

Organizations requiring larger-scale task datasets, additional scenarios, customized benchmark environments, or commercial licensing can contact Tuchong AI Lab.

如果需要更大规模的任务数据、更多场景、定制化 Benchmark 环境或商业授权，可联系图虫 AI 实验室。

---

<div align="center">

**TuChong-Terminal-Bench v1.0.0** — Executable terminal-agent tasks with reproducible environments and verifiable outcomes

**环境可复现、结果可验证的终端智能体可执行任务**

</div>
