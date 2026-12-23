<div align="center">

# TuChong-Terminal-Bench

**面向终端智能体的可执行任务评测基准：Docker 环境可复现、任务结果可验证**

**A benchmark dataset for evaluating terminal agents through executable tasks, with reproducible Docker environments and verifiable outcomes**

[![Tasks](https://img.shields.io/badge/Public_Release-3_Tasks-3B82F6?style=flat-square)](#任务覆盖--task-coverage)
[![Categories](https://img.shields.io/badge/Categories-CAD_%C2%B7_Layout_%C2%B7_Video-10B981?style=flat-square)](#任务覆盖--task-coverage)
[![Verifier Checks](https://img.shields.io/badge/Verifier_Checks-46_Fixed-8B5CF6?style=flat-square)](#质量与评测--quality--evaluation)
[![Trajectories](https://img.shields.io/badge/Trajectories-Not_In_This_Release-6B7280?style=flat-square)](#轨迹--trajectories)
[![Reference Runs](https://img.shields.io/badge/Oracle_%C2%B7_NOP-3%2F3_%C2%B7_3%2F3-F59E0B?style=flat-square)](#质量与评测--quality--evaluation)
[![Verifier Matrix](https://img.shields.io/badge/Verifier_Matrix-41_of_42_Declared-EAB308?style=flat-square)](#质量与评测--quality--evaluation)
[![Architecture](https://img.shields.io/badge/Runtime-linux%2Farm64-0EA5E9?style=flat-square)](#可复现性--reproducibility)
[![Release](https://img.shields.io/badge/Release-v1.0.0-3F3F46?style=flat-square)](https://github.com/tuchong-ai/TuChong-Terminal-Bench/releases/tag/v1.0.0)
[![Access](https://img.shields.io/badge/Access-Public_Release_%C2%B7_Demo_License-EF4444?style=flat-square)](#数据获取--data-access)

<p>
  <a href="#数据集概览--dataset-overview">概览</a> ·
  <a href="#公开发布--public-release">公开发布</a> ·
  <a href="#任务覆盖--task-coverage">任务</a> ·
  <a href="#数据集统计--dataset-statistics">统计</a> ·
  <a href="#轨迹--trajectories">轨迹</a> ·
  <a href="#仓库结构--repository-layout">仓库结构</a> ·
  <a href="#快速上手--quick-start">快速上手</a> ·
  <a href="#任务格式--task-format">任务格式</a> ·
  <a href="#质量与评测--quality--evaluation">质量</a> ·
  <a href="#数据获取--data-access">数据获取</a> ·
  <a href="#许可与引用--license--citation">许可</a> ·
  <a href="#联系方式--contact">联系方式</a>
</p>

</div>

> **说明**：本文件是 [`README.md`](README.md) 的中文版本，内容与英文版保持一致；如有出入，以英文版为准。

---

## 数据集概览 · Dataset Overview

**图虫 TuChong-Terminal-Bench** 面向终端智能体（通过命令行完成专业任务的模型）：任务是可执行的，交付物可被客观检查——从工程图纸重建的 STEP 三维模型、以场景文件描述的电商长图排版、以及一支合成视频。每个任务都是自包含的 **Harbor 原生** 任务包：由摘要固定的基础镜像构建的 Docker 环境、面向智能体的原始指令、程序化的 Oracle 参考解，以及只对收集到的交付物判分的确定性验证器。任务内容、环境、验证器与判分逻辑均按交付版本公开（`cad-model` 有两处经任务负责人批准的修正，见下方说明）。

**TuChong-Terminal-Bench** evaluates terminal agents — models that complete professional tasks by working in a shell — on executable jobs with objectively checkable deliverables: a STEP CAD model reconstructed from an engineering drawing, a promotion long-image layout described as a scene file, and a composited video. Every task is a self-contained **Harbor-native** package with a Docker environment built from digest-pinned bases, an exact agent-facing instruction, a programmatic Oracle reference solution, and a deterministic verifier that judges only the collected deliverable. Task content, environments, verifiers and scoring logic are published as delivered, with two owner-approved corrections in `cad-model` (noted below).

本仓库发布 **正式公开版本（`v1.0.0`）**：全部 **3 个任务**，覆盖 3 个类别，共 **46 项固定验证检查**。每个任务均通过 Harbor Oracle 与 NOP 参考运行（3/3 Oracle `1.0`、3/3 NOP `0.0`）和验证器变异矩阵（42 个声明用例中 41 个符合预期，唯一不符的一例已如实披露）。本版本**不含智能体轨迹**，也**不设难度标签**。公开版本数据免费供非商业学术研究与评估使用；商业用途需另行书面授权，详见 [数据获取](#数据获取--data-access)。

**This repository hosts the public release (`v1.0.0`)**: all **3 tasks** in 3 categories, with **46 fixed verifier checks** in total. Every task was validated with Harbor Oracle and NOP reference runs (3/3 Oracle `1.0`, 3/3 NOP `0.0`) and a verifier mutation matrix (41 of 42 declared cases match their expectation; the one mismatch is disclosed). The release contains **no agent trajectories** and assigns **no difficulty labels**. The public release data is free for non-commercial academic research and evaluation; commercial use requires a separate written license — see [Data Access](#数据获取--data-access).

TuChong-Terminal-Bench 是图虫 AI 实验室公开的第三个 Benchmark，与 [TuChong-SWE-bench-Multilingual](https://github.com/tuchong-ai/TuChong-SWE-bench-Multilingual)、[TuChong-OSWorld](https://github.com/tuchong-ai/TuChong-OSWorld) 采用同一套打包、文档与发布标准。任务采用 Harbor 任务格式（Harbor 是 Terminal-Bench 2.0 所使用的框架）。

TuChong-Terminal-Bench is the third public benchmark of Tuchong AI Lab, alongside [TuChong-SWE-bench-Multilingual](https://github.com/tuchong-ai/TuChong-SWE-bench-Multilingual) and [TuChong-OSWorld](https://github.com/tuchong-ai/TuChong-OSWorld), and follows the same packaging, documentation and release standard. Tasks use the Harbor task format (Harbor is the framework behind Terminal-Bench 2.0).

> **版本说明**：`v1.0.0` 为首个公开版本。任务文件按交付原样公开，仅 `cad-model` 有两处经任务负责人批准的修改，用于保持其指令与环境一致（见 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)）；每个任务目录新增了 `README.md` 与 `task_spec.md`，Harbor 运行任务时不读取它们（`README.md` 仅计入 Harbor 的包内容哈希）。详见 [`CHANGELOG.md`](CHANGELOG.md)。
>
> **Release line.** `v1.0.0` is the first public release. Task files are shipped as delivered, with two owner-approved edits in `cad-model` that keep its instruction and environment consistent (see [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)); each task directory gained a `README.md` and a `task_spec.md`, which Harbor does not read to run a task (`README.md` is only covered by Harbor's package content hash). See [`CHANGELOG.md`](CHANGELOG.md).

---

## 公开发布 · Public Release

- **公开内容**：全部 3 个任务的 Harbor 原生任务包、Docker 环境定义与输入素材、Oracle 参考解、验证器及其配置、数据集索引与摘要、验证证据，以及构建与校验工具。
- **未公开内容**：智能体轨迹（本版不含）、内部评测基础设施，以及定制数据与服务；公开数据的商业用途需另行书面授权，详见 [数据获取](#数据获取--data-access)。
- **未做降质**：指令、环境、素材、验证器与判分逻辑即交付的任务包，仅 `cad-model` 有两处经任务负责人批准的修改，用于保持其指令与环境一致。其余已知的不完善之处以披露方式呈现，不做修改——详见 [质量与评测](#质量与评测--quality--evaluation)。

- **What is public:** all three tasks as Harbor-native packages, their Docker environment definitions and inputs, Oracle reference solutions, verifiers and their configuration, dataset indexes and digests, validation evidence, and build and verification tooling.
- **What is not public:** agent trajectories (none are included in this release), internal evaluation infrastructure, and custom datasets or services. Commercial use of the public data requires a separate written license — see [Data Access](#数据获取--data-access).
- **Nothing was simplified:** instructions, environments, inputs, verifiers and scoring logic are the delivered task packages, apart from two owner-approved edits in `cad-model` that keep its delivered instruction and environment consistent. Other known imperfections in the packages are disclosed rather than edited — see [Quality & Evaluation](#质量与评测--quality--evaluation).

---

## 任务覆盖 · Task Coverage

| Task ID | 任务 | 类别 | 指令语言 | 环境 | 难度¹ | 验证器 | Oracle / NOP |
|---|---|---|---|---|---|---|---|
| `cad-model` | 角形拉手三维重建 · Angled Pull Handle Reconstruction | `cad-modeling` · 三维建模 | English | Python 3.12 + OpenCASCADE 7.9.3 · 2 CPU / 4 GB | — | 7 项检查 | 1.0 / 0.0 |
| `618-beauty` | 618 年中美妆大促长图排版 · 618 Beauty Promo Long-Image Layout | `graphic-design` · 平面设计 | 中文 | Python 3.12 + Pillow + NumPy · 2 CPU / 2 GB | — | 28 项检查 | 1.0 / 0.0 |
| `phone-ad-screen-replacement` | 手机广告换屏合成 · Phone Ad Screen Replacement | `video-editing` · 视频剪辑 | 中文 | Python 3.12 + FFmpeg 7.1 + OpenCV 4.12 · 4 CPU / 8 GB | — | 11 项检查 | 1.0 / 0.0 |

> ¹ 本版本**不设难度标签**：任务包未声明难度，也未进行难度校准——详见[难度校准披露](#难度校准披露--difficulty-calibration-disclosure)。
>
> ¹ This release assigns **no difficulty labels**: the task packages declare none and no difficulty calibration has been run — see [Difficulty Calibration Disclosure](#难度校准披露--difficulty-calibration-disclosure).
>
> `graphic-design` 类别为数据集编者标注；另两个类别来自任务元数据（`Hardware / CAD` 与 `video-editing`）。
>
> The `graphic-design` category is a curator-assigned label; the other two come from task metadata (`Hardware / CAD` and `video-editing`).

**任务要点 · Task highlights**

- **`cad-model` — 角形拉手三维重建。** 阅读零件 P1CA-10-48 的工程图纸（主视图、安装面视图、右视图、局部剖视与三维渲染图，中文标注），以毫米为单位将其建模为单一封闭实体：Ø10 mm 圆杆、两安装轴间距 48 mm、R15 弯曲半径并与其他段相切过渡、60° 倾斜腿，以及每个安装脚上沿中心轴的一个 M5 盲孔底孔（Ø4.134 mm、15.6 mm 深、120° 钻尖、45° 入口倒角）。导出 STEP 文件；任意刚体放置均可。
- **`618-beauty` — 618 年中美妆大促长图排版。** 使用 22 个给定素材，以场景 JSON 排版一张 800 × 1600 px 的竖版促销长图：19 项必需内容各出现一次且不低于最低尺寸；券面额与使用门槛、商品图与名称与价格彼此邻近，且明显更接近自己的配对对象。
- **`phone-ad-screen-replacement` — 手机广告换屏合成。** 逐帧跟踪 4096 × 2160 办公室镜头中的绿幕显示器，把给定的手机广告以透视方式合成进去，保持场景其余部分不变，携带广告的同步原声，交付 9.05–9.25 秒的 4096 × 2160 H.264 / AAC MP4。

---

## 数据集统计 · Dataset Statistics

| 指标 | 公开版本（本仓库） |
|---|---:|
| 任务数 | 3 |
| 类别 | 3（`cad-modeling`、`graphic-design`、`video-editing`） |
| 固定验证检查 | 46（7 / 28 / 11） |
| 指令语言 | 英文 ×1、中文 ×2 |
| 验证器变异矩阵 | 42 个声明用例，41 个符合（16/16 · 12/12 · 13/14）；2 个探针 |
| 智能体轨迹 | 0（本版本不含） |
| 难度标签 | 无（未校准） |
| Docker 镜像 | 3 个（`linux/arm64`）；镜像包 540,919,104 字节（≈516 MiB） |
| 已验证运行架构 | `linux/arm64` |
| 任务包版本 | `1.0.0` / `1.0.0` / `0.1.0` |
| 许可 | Public Dataset License（非商业学术研究/评估免费；商业用途需书面授权） |

本表数字由 `tools/build_release.py` 基于仓库内容与验证证据计算并写入 `bundle.json` / `INDEX.jsonl`；`tools/verify_dataset.py` 在本表与之不一致时报错。

The figures in this table are derived by `tools/build_release.py` into `bundle.json` and `INDEX.jsonl`; `tools/verify_dataset.py` fails if this table disagrees with them.

逐任务元数据、摘要哈希与 Oracle/NOP 结果见 [`INDEX.jsonl`](INDEX.jsonl)；机器可读清单见 [`bundle.json`](bundle.json)。Per-task metadata, digests and Oracle/NOP results are in [`INDEX.jsonl`](INDEX.jsonl); the machine-readable bundle manifest is [`bundle.json`](bundle.json).

---

## 轨迹 · Trajectories

**本版本不含智能体轨迹。** `v1.0.0` 未使用任何模型运行任务，因此仓库不发布任何 rollout、截图或成功率。仓库包含的是：

- 每个任务中的 `solution/solve.sh`——程序化的 Oracle 参考解，用于证明任务可解、验证器接受正确结果。它不是模型轨迹。
- `docs/validation/`——Harbor Oracle 与 NOP 试跑摘要，以及验证器矩阵结果。

请勿将本数据集描述为包含轨迹。后续版本如新增轨迹，其格式将在 `docs/` 中说明并列入 `CHANGELOG.md`。

**This release contains no agent trajectories.** No model was run against the tasks for `v1.0.0`, and the repository therefore publishes no rollouts, screenshots or success rates. `solution/solve.sh` in each task is a programmatic Oracle reference solution, not a model trajectory; `docs/validation/` holds Harbor Oracle and NOP trial summaries and verifier matrix results. Do not describe this dataset as including trajectories. If a later release adds them, the format will be documented in `docs/` and listed in `CHANGELOG.md`.

---

## 仓库结构 · Repository Layout

```text
TuChong-Terminal-Bench/
├── README.md                     # 本文件（英文）· This file (English)
├── README.zh-CN.md               # 中文说明 · Chinese README
├── LICENSE                       # 数据许可 · Public dataset license
├── NOTICE / THIRD_PARTY_NOTICES.md
├── CITATION.cff                  # 引用元数据 · Citation metadata
├── CHANGELOG.md                  # 发布记录 · Release history
├── DATA_CARD.md                  # 数据卡（英文原版）· Data card (canonical, EN)
├── DATA_CARD.zh-CN.md            # 数据卡中文译本 · Data card (Chinese)
├── INDEX.jsonl                   # 任务索引（3 条）· Task index (3 entries)
├── bundle.json                   # 机器可读清单 · Machine-readable bundle manifest
├── CHECKSUMS.sha256              # 校验和 · SHA-256 checksums
├── assets/                       # 仓库资源 · Repository assets
├── tools/
│   ├── build_release.py          # 生成索引/清单/校验和 · Regenerate indexes, manifests, checksums
│   ├── build_image_archive.py    # 打包 Release 镜像 · Pack the Release image archive
│   ├── build_oneshot.py          # 打包一站式完整包 · Build the one-shot Release archive
│   ├── verify_dataset.py         # 完整性校验 · Integrity verification
│   ├── reference_runs.py         # 参考运行与证据采集 · Harbor lint + Oracle + NOP with evidence
│   └── verifier_matrix/          # 验证器变异矩阵 · Verifier mutation matrices
├── docs/
│   ├── TASK_FORMAT.md            # 任务格式 · Task package format
│   ├── HARBOR_FORMAT.md          # Harbor 格式 · Harbor-native format
│   ├── VERIFIER_SPEC.md          # 验证器规格 · Verifier specification
│   ├── ENVIRONMENT_BUILD.md      # 环境构建 · Images, build contract, architecture
│   ├── DIFFICULTY_CALIBRATION.md # 难度校准 · Calibration status and design
│   ├── KNOWN_LIMITATIONS.md      # 已知局限 · Disclosures
│   ├── RELEASE_REPORT.md         # 发布报告 · Release report
│   └── validation/               # 参考运行与矩阵证据 · Reference-run and matrix evidence
├── images/
│   ├── images.jsonl              # 镜像清单 · Image manifest
│   ├── README.md
│   └── TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst   # ← 需从 Release 下载 · download from Releases
└── harbor/                       # Harbor 原生包 · Harbor-native package
    ├── README.md
    ├── build.sh                  # 构建三个任务镜像 · Build the three task images
    ├── dataset.toml              # 带任务树摘要的数据集清单 · Dataset manifest with task-tree digests
    └── tasks/
        ├── cad-model/
        ├── 618-beauty/
        └── phone-ad-screen-replacement/
```

预构建 Docker 镜像归档不入 Git，作为 GitHub Release 资产发布，详见 [快速上手](#快速上手--quick-start)。

The prebuilt Docker image archive is **not** committed to Git; it is published as a GitHub Release asset — see [Quick Start](#快速上手--quick-start).

> **内部标识说明。** 任务包中部分文件名、模块名与环境变量名带有作者流水线的内部标识：`l2d_scene.py` 与 "Layer2Design"（`618-beauty`）、`L2D_VISUAL_JUDGE*` 变量（`618-beauty`）、以及验证器报告中的 `cad-bench` 工具名（`cad-model`）。这些标识不影响任务运行；发布时选择披露而非改名（`cad-model` 任务包的来源问题列于 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)）。
>
> **Internal identifiers.** Some file, module and environment-variable names in the task packages carry identifiers from the authors' pipeline: `l2d_scene.py` and "Layer2Design" (`618-beauty`), the `L2D_VISUAL_JUDGE*` variables (`618-beauty`), and the `cad-bench` tool name in a verifier report (`cad-model`). They are identifiers from the authors' pipeline, have no effect on how the tasks run, and are disclosed rather than renamed (the provenance of the `cad-model` package is listed in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).

---

## 快速上手 · Quick Start

**环境要求**

- 支持运行 **`linux/arm64`** 镜像的 Docker Engine（已验证架构；原生 x86_64 **未经验证**），加载镜像包时约需 5 GB 空闲磁盘（≈2.0 GB 镜像层加上解压后的 tar）。
- [Harbor](https://github.com/harbor-framework/harbor) `0.31.0`（已测试版本；要求 Python ≥ 3.12；`0.27.0` 亦已验证，结果一致）。
- 宿主机 Python ≥ 3.11，用于 `tools/verify_dataset.py` 与 `tools/build_release.py`。
- `git`、`curl` 或 `gh`，以及用于解压镜像包的 `zstd`。
- 从源码冷构建镜像时需要联网（Docker Hub、`deb.debian.org`、`pypi.org`）。

**Requirements**

- Docker Engine able to run **`linux/arm64`** images (the verified architecture; native x86_64 is NOT VERIFIED), ~5 GB free disk when loading the image archive (≈2.0 GB of image layers plus the decompressed tar).
- [Harbor](https://github.com/harbor-framework/harbor) `0.31.0` (tested; requires Python ≥ 3.12). Harbor `0.27.0` was also verified with identical results.
- Python ≥ 3.11 on the host for `tools/verify_dataset.py` and `tools/build_release.py`.
- `git`, `curl` or `gh`, and `zstd` for downloading and unpacking the image archive.
- Network access on a cold build from source (Docker Hub, `deb.debian.org`, `pypi.org`).

**Release 资产（`v1.0.0`）**

| 资产 | 大小 | SHA-256 |
|---|---|---|
| `TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst` — 预构建 arm64 镜像（3 个任务） | 540,919,104 字节（≈516 MiB） | `7d8b5c78253ac498b9c83f94024a2aea06d731ba515315010839bc10d7f83ce7` |
| `TuChong-Terminal-Bench-v1.0.0.tar.zst` — 仓库 + 镜像一站式完整包 | 见 Release 说明 | 见 Release 说明 |

```bash
# 安装已测试的 Harbor 版本 · Install the tested Harbor release
uv tool install harbor==0.31.0 --python 3.12      # 或在任意 Python >= 3.12 环境中：pip install harbor==0.31.0
harbor --version                                  # 0.31.0
```

```bash
# 1) 克隆仓库 · Clone this repository
git clone https://github.com/tuchong-ai/TuChong-Terminal-Bench.git
cd TuChong-Terminal-Bench

# 2) 下载预构建镜像包到 images/ · Download the prebuilt arm64 image archive into images/
gh release download v1.0.0 \
  -R tuchong-ai/TuChong-Terminal-Bench \
  -O images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst \
  TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst
# 或 · or
curl -L -o images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst \
  https://github.com/tuchong-ai/TuChong-Terminal-Bench/releases/download/v1.0.0/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst

# 3) 校验完整性 · Verify integrity
shasum -a 256 -c CHECKSUMS.sha256        # 全部文件 OK · every checksummed file reports OK
python3 tools/verify_dataset.py .        # 结构、摘要、证据、校验和

# 4) 加载三个 Docker 镜像 · Load the three Docker images
zstd -d images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst -o /tmp/tuchong-terminal-bench-images.tar
docker load -i /tmp/tuchong-terminal-bench-images.tar && rm /tmp/tuchong-terminal-bench-images.tar

# 5) Harbor 参考运行 · Harbor reference runs
harbor lint harbor/tasks/cad-model
harbor run -p harbor/tasks/cad-model -a oracle --job-name demo_oracle_cad --yes
harbor run -p harbor/tasks/cad-model -a nop    --job-name demo_nop_cad    --yes
# 预期：oracle reward 1.0（7/7 检查通过），nop reward 0.0
# Repeat for harbor/tasks/618-beauty (28 checks) and harbor/tasks/phone-ad-screen-replacement (11 checks)

# 6) 运行你自己的智能体 · Run your own agent
harbor run -p harbor/tasks/cad-model -a <your-agent> -m <your-model> --job-name demo_agent_cad --yes

# 7) 可选：重跑验证器变异矩阵 · Optional: re-run the verifier matrices
python3 tools/verifier_matrix/run_matrix.py --task cad-model
```

加载镜像包为可选步骤。任务包不引用镜像标签，Harbor 会自行依据 `environment/Dockerfile` 构建任务镜像；镜像包的作用是让经过验证的镜像层在本地可用，便于检视或直接运行（`docker run --rm -it tuchong-terminal-bench/cad-model:v1.0.0 bash`）。

Loading the image archive is optional. The task packages do not reference image tags, so Harbor builds each task image from `environment/Dockerfile` itself; the archive makes the exact validated layers available locally and lets you inspect or run them (`docker run --rm -it tuchong-terminal-bench/cad-model:v1.0.0 bash`).

**一站式压缩包**：`TuChong-Terminal-Bench-v1.0.0.tar.zst`（Release 资产）包含本仓库 `v1.0.0` 全部内容及镜像归档，解压后无需额外下载，即可通过 `shasum -a 256 -c CHECKSUMS.sha256` 校验全部文件。（`README*`、`LICENSE`、`CITATION.cff`、`.gitignore`、顶层 `assets/` 目录与 `CHECKSUMS.sha256` 自身按设计不纳入校验覆盖范围，详见 `tools/verify_dataset.py`。）

**One-shot archive**: `TuChong-Terminal-Bench-v1.0.0.tar.zst` (Release asset) contains this repository at tag `v1.0.0` plus the image archive, so after extraction `shasum -a 256 -c CHECKSUMS.sha256` verifies every checksummed file without further downloads. (`README*`, `LICENSE`, `CITATION.cff`, `.gitignore`, the top-level `assets/` directory, and `CHECKSUMS.sha256` itself are excluded from checksum coverage by design; see `tools/verify_dataset.py`.)

---

## 任务格式 · Task Format

每个任务都是 `harbor/tasks/<task_id>/` 下自包含的任务包：

| 路径 | 作用 |
|---|---|
| `instruction.md` | 面向智能体的原始提示词（按作者原稿为英文或中文）。 |
| `task.toml` | Harbor 配置：包名与版本、元数据、交付物路径、超时、资源配额、`environment_mode = "separate"`。 |
| `task_spec.md` | 任务目标、必需结果、环境与验证器概览。 |
| `environment/Dockerfile` | 任务镜像，基于摘要固定的 `python:3.12` 基础镜像构建。 |
| `environment/…` | 任务输入：图纸、素材与场景运行时，或源视频。 |
| `solution/solve.sh` | 程序化 Oracle 参考解（不是智能体运行结果）。 |
| `tests/test.sh` | Harbor 验证器入口；运行验证器并写入 `/logs/verifier/reward.*`。 |
| `tests/Dockerfile` | 专用验证器镜像（仅 `cad-model`）；其余两个任务的验证器使用任务镜像的新副本。 |

交付物从 `task.toml[artifacts]` 声明的绝对路径收集，并在独立的容器中验证。完整说明与摘要见 [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) 与 [`INDEX.jsonl`](INDEX.jsonl)。

Each task is a self-contained package under `harbor/tasks/<task_id>/`. Artifacts are collected from the absolute paths declared in `task.toml[artifacts]` and verified in a separate container. Full details and digests: [`docs/TASK_FORMAT.md`](docs/TASK_FORMAT.md) and [`INDEX.jsonl`](INDEX.jsonl).

---

## Harbor 格式 · Harbor Format

`harbor/` 目录是一个 Harbor 原生数据集：

```bash
cd harbor && bash build.sh        # 从源码构建三个任务镜像（或 docker load Release 镜像包）
python3 tools/build_image_archive.py   # 用这些镜像重建 Release 镜像包

harbor lint harbor/tasks/cad-model
harbor run -p harbor/tasks/cad-model -a oracle --job-name demo_oracle_cad --yes
harbor run -p harbor/tasks/cad-model -a nop    --job-name demo_nop_cad    --yes
```

- 任务 schema `1.4`；已用 Harbor `0.31.0` 测试，并在 `0.27.0` 上验证。
- `[verifier] environment_mode = "separate"`——验证器在全新的容器中对收集到的交付物判分。
- 任务未设置 `[environment].docker_image`；Harbor 依据 `environment/Dockerfile` 构建镜像，并在试次结束后删除自己构建的镜像。
- `harbor/dataset.toml` 列出全部三个任务，任务树摘要等于 Harbor 的包内容哈希。

详见 [`harbor/README.md`](harbor/README.md) 与 [`docs/HARBOR_FORMAT.md`](docs/HARBOR_FORMAT.md)。

The `harbor/` directory is a Harbor-native dataset: task schema `1.4`, tested with Harbor `0.31.0` and verified with `0.27.0`; verifiers run in a separate container (`environment_mode = "separate"`); the tasks set no `docker_image`, so Harbor builds from `environment/Dockerfile`; `harbor/dataset.toml` lists all three tasks with task-tree digests equal to Harbor's package content hash.

---

## 质量与评测 · Quality & Evaluation

| 门禁 | 结果 |
|---|---|
| 固定检查清单验证器 | 3 个任务共 46 项检查（7 / 28 / 11）；全部通过得 1.0；交付物缺失按不通过处理 |
| Harbor lint | 3/3 通过 |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0（全部检查通过），3/3 NOP = 0.0；0 个出错试次 |
| 验证器变异矩阵 | 42 个声明用例中 41 个符合预期（`cad-model` 16/16、`618-beauty` 12/12、`phone-ad-screen-replacement` 13/14）；另记录 2 个探针 |
| 任务摘要 | `harbor/dataset.toml` 的摘要与三个任务的 Harbor 包内容哈希一致 |
| 数据集完整性 | `tools/verify_dataset.py` ALL PASS；`CHECKSUMS.sha256` 覆盖全部载荷文件与镜像包（元数据文档按设计除外） |
| 安全 / 许可扫描 | 文本文件中无凭据、本机路径或内部 URL；第三方运行时与素材声明见 `THIRD_PARTY_NOTICES.md` |

**验证器设计。** 每个验证器都有固定的检查清单与二值奖励。`cad-model` 将提交的实体与参考实体在五项质量属性上比较，并做与姿态无关的表面与孔内探针匹配。`618-beauty` 检查 19 项内容各出现一次、尺寸足够、未被遮挡且紧邻正确的配对对象。`phone-ad-screen-replacement` 检查交付规格、合成画面与音频。完整规格见 [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md)。

**已披露的验证器局限。** 变异矩阵发现一处误通过（false pass）与一处能力边界，均来自交付的验证器，保持原样未改：

- `phone-ad-screen-replacement`：容器中音轨起点延迟 0.5 秒的输出得到 `reward = 1.0`，而播放器实际会晚播音频（采样级的延迟会被拒绝）。
- `618-beauty`：自动验证器不评判设计质量——接近最低尺寸的简陋三栏版式同样得到 `reward = 1.0`。

全部披露（包括对交付的 `cad-model` 任务包所做的两处经批准的修改、以及智能体容器默认可联网）见 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)。完整方法见 [`DATA_CARD.zh-CN.md`](DATA_CARD.zh-CN.md)。

**Verifier design.** Every verifier has a fixed list of checks and a binary reward. `cad-model` compares the submitted solid with a reference solid on five mass properties and on pose-independent surface and bore probes. `618-beauty` checks that 19 elements are present once each, large enough, unobscured and next to the right partner. `phone-ad-screen-replacement` checks the delivery specification, the composited picture and the audio. **Disclosed verifier limits:** one false pass (`phone-ad-screen-replacement`, delayed audio track start) and one scope limit (`618-beauty`, design quality is not judged) are inherited from the delivered verifiers and left unchanged. All disclosures are in [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md). Full methodology: [`DATA_CARD.md`](DATA_CARD.md).

---

## 可复现性 · Reproducibility

- **基础镜像固定**：`python:3.12-slim@sha256:2f17fc04…`、`python:3.12.14-slim-trixie@sha256:2f17fc04…` 与 `python:3.12-slim-bookworm@sha256:44cf1793…`；`pip` 安装的每个包均有精确版本。apt 软件包与 `harbor-rewardkit` 的传递依赖未固定。
- **初始状态无状态**：全部输入在构建时写入镜像；`phone-ad-screen-replacement` 在构建过程中依据 `inputs.sha256` 校验素材。环境、Oracle 解与验证器均无随机性。
- **镜像固定**：预构建 arm64 镜像作为 Release 资产发布，SHA-256 记录在 `CHECKSUMS.sha256`；`images/images.jsonl` 记录镜像 ID 与大小。
- **摘要**：`INDEX.jsonl` 记录指令、环境、测试、参考解与任务树的 SHA-256；`harbor/dataset.toml` 记录任务树摘要；全部载荷文件由 `CHECKSUMS.sha256` 覆盖。
- **证据**：参考运行与矩阵结果记录在 `docs/validation/`，由 `tools/reference_runs.py` 与 `tools/verifier_matrix/run_matrix.py` 重新生成。
- **自检**：`python3 tools/verify_dataset.py .` 校验数据包、索引、摘要、证据与校验和；`python3 tools/build_release.py --check` 证明生成文件未被手工修改。
- **参考运行**：Harbor `0.31.0` 与 `0.27.0` 上三个任务均为 Oracle 1.0 / NOP 0.0。
- **架构**：运行验证在原生 `linux/arm64` 上完成。原生 `x86_64` **未经验证**——见 [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md)。

Pinned digest-pinned bases and exact `pip` versions; stateless initial state with no randomness; image archive and every payload file covered by SHA-256; instruction/environment/tests/solution/task-tree digests in `INDEX.jsonl`; reference-run and matrix evidence under `docs/validation/`; self-checks `python3 tools/verify_dataset.py .` and `python3 tools/build_release.py --check`. Reference runs: Oracle 1.0 / NOP 0.0 for all three tasks on Harbor `0.31.0`. Runtime verification was performed on native `linux/arm64`; native `x86_64` is **NOT VERIFIED**.

---

## 数据获取 · Data Access

本仓库公开版本数据（全部三个任务包与验证证据）按仓库 [`LICENSE`](LICENSE) 免费供**非商业学术研究与评估**使用；商业用途、企业内部评测、再分发与定制数据服务需另行取得图虫 AI 实验室的书面授权。

The public release data in this repository — all three task packages and the validation evidence — is **free for non-commercial academic research and evaluation** under the repository [`LICENSE`](LICENSE). Commercial use, internal business evaluation, redistribution, and custom dataset services require a separate written license from Tuchong AI Lab.

| 数据层级 | 学术研究 | 商业用途 |
|---|---|---|
| **公开版本** | 按许可免费下载 | 联系获取商业授权 |
| **定制数据 / 服务** | 单独沟通 | 定制商业报价 |

**商业与定制服务**

- 公开任务包的商业授权。
- 定制任务编写、更多场景、私有评测环境，以及适配客户的智能体 harness。
- 公开版本数据包含全部三个任务；内部评测基础设施与定制数据不在本仓库内。

**申请方式**：请发送邮件说明姓名、单位、角色、用途（学术 / 商业）与目标数据集，团队将回复许可条款与报价。详见 [联系方式](#联系方式--contact)。

**Commercial and custom services**: commercial licensing for the public task packages; custom task authoring, additional scenarios, private evaluation environments, and adaptation to customer agent harnesses. **To apply**: email your name, institution, role, intended use (academic / commercial), and target dataset. See [Contact](#联系方式--contact).

---

## 难度校准披露 · Difficulty Calibration Disclosure

**难度标签：无。校准：未运行。**

任务包未声明难度，本版本也不指定难度。未使用任何模型评测，因此没有任何通过率数据。Oracle / NOP 参考运行只证明任务可解与验证器行为，不代表难度；验证检查的数量描述的是验证器结构，而非难度。不应将本版本用于排行榜或经过校准的差异比较。未来校准方案的设计见 [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)。

**Difficulty labels: NONE. Calibration: NOT RUN.** The task packages declare no difficulty and this release assigns none. No model was evaluated, so there is no pass-rate data of any kind. Oracle / NOP reference runs prove solvability and verifier behaviour, not difficulty; the number of verifier checks describes verifier structure, not difficulty. Do not use this release for leaderboard ranking or calibrated-difference claims.

---

## 许可与引用 · License & Citation

- 公开版本数据仅授权**非商业学术研究与评估**使用——免费使用、**不得再分发或再发布**、**须规范引用**；商业用途需另行书面授权。详见 [`LICENSE`](LICENSE)。
- 任务内容、验证器、环境定义与文档为图虫 AI 实验室专有；第三方运行时软件（Debian 软件包、Python、OpenCASCADE 绑定、Pillow、NumPy、OpenCV、FFmpeg 及 Reward Kit 依赖）保留其各自许可，其中 FFmpeg 二进制包含 GPL 授权组件。任务输入素材为实验室自制或已获再分发授权（图虫 AI 实验室已确认），见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- 上游 Harbor 框架为外部 Apache-2.0 软件，未包含在本仓库中。

- Public release data in this repository is licensed for **non-commercial academic research and evaluation** — free to use, **no redistribution or re-release**, **citation required**; commercial use requires a written license. See [`LICENSE`](LICENSE).
- Third-party runtime software (Debian packages, Python, OpenCASCADE bindings, Pillow, NumPy, OpenCV, FFmpeg, Reward Kit and its dependencies) remains under its own licenses; the FFmpeg binaries are built with GPL-licensed components. The task input media are lab-produced or licensed for redistribution, as confirmed by Tuchong AI Lab — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The upstream Harbor framework is external Apache-2.0 software and is not vendored in this repository.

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

## 联系方式 · Contact

| 渠道 | 联系方式 |
|---|---|
| 📧 **邮箱** | <a href="mailto:&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;">&#122;&#104;&#97;&#110;&#103;&#106;&#105;&#110;&#112;&#101;&#110;&#103;&#64;&#109;&#97;&#105;&#108;&#46;&#116;&#117;&#99;&#104;&#111;&#110;&#103;&#46;&#99;&#111;&#109;</a> |
| 🌐 **AIGC 数据平台** | [stock.tuchong.com/landing-page/aigc](https://stock.tuchong.com/landing-page/aigc?source=tc_pc_home) |
| 🏢 **组织** | [github.com/tuchong-ai](https://github.com/tuchong-ai) |

如果需要更大规模的任务数据、更多场景、定制化 Benchmark 环境或商业授权，可联系图虫 AI 实验室。

Organizations requiring larger-scale task datasets, additional scenarios, customized benchmark environments, or commercial licensing can contact Tuchong AI Lab.

---

<div align="center">

**TuChong-Terminal-Bench v1.0.0** — 环境可复现、结果可验证的终端智能体可执行任务

**Executable terminal-agent tasks with reproducible environments and verifiable outcomes**

</div>
