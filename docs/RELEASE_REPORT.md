# 发布报告 · Release Report — TuChong-Terminal-Bench v1.0.0

> 版本 `v1.0.0`（首个公开版本）· 报告日期 2026-12-23 · 仓库 <https://github.com/tuchong-ai/TuChong-Terminal-Bench>
>
> **状态：已获任务负责人批准发布（2026-12-23）。** 本报告随 tag `v1.0.0` 入库，记录发布前的验证与确认情况；
> 发布操作本身（推送、Release 资产）以 GitHub 为准。确认记录见第 9、11 节。
>
> Status: approved for publication by the task owner on 2026-12-23. This report is part of tag `v1.0.0`
> and records the pre-publication validation and confirmations; see sections 9 and 11.

## 0. 结论摘要 · Executive Summary

| 项 | 结果 |
|---|---|
| 数据来源 | 第三次交付的任务包（62 个文件）；仅 `cad-model` 有两处经任务负责人批准的修改 |
| 公开任务 | 3 个 |
| 固定验证检查 | 46 项（7 / 28 / 11） |
| Harbor 参考运行 | Oracle 3/3 = `1.0`，NOP 3/3 = `0.0`，0 个出错试次；Harbor 0.31.0 与 0.27.0 结果一致（`linux/arm64`） |
| 验证器变异矩阵 | 42 个声明用例中 41 个符合预期；1 处误通过、1 处能力边界已披露 |
| 数据集完整性 | `tools/verify_dataset.py` 84 项检查 ALL PASS；`CHECKSUMS.sha256` 逐个文件匹配 |
| 独立复现 | 干净克隆中按 Quick Start 逐步复现，结果与已提交证据一致（第 10 节） |
| 轨迹 / 难度 | 不含智能体轨迹；不设难度标签，未做难度校准 |
| 发布前确认 | 素材授权、`cad-model` 来源、`LICENSE` 条款——任务负责人已于 2026-12-23 全部确认（第 9、11 节） |

**相对上一版候选的变化**：第三次交付替换了 `cad-model` 的图纸（矢量图 `preview.svg`，取代带第三方水印的
`preview.png`）并修正了指令，把 `618-beauty` 的名称与版本移入 `[task]` 节。此前披露的两项问题（指令引用不存在的
文件、`harbor sync` 看不到 `618-beauty`）已随之解决。

## 1. 与参考仓库的风格对比 · Style Comparison

设计基准为同一实验室的两个公开仓库：`tuchong-ai/TuChong-SWE-bench-Multilingual` 与 `tuchong-ai/TuChong-OSWorld`
（v3.2.0，最新的模板）。逐项对齐情况如下。

| 维度 | TuChong-OSWorld（参考） | TuChong-Terminal-Bench（本仓库） |
|---|---|---|
| README 首屏 | 居中标题 + 英/中定位语 + shields flat-square 徽章 + 锚点导航 | 相同结构，徽章改为本数据集的指标 |
| README 语言 | 英文主文档 + `README.zh-CN.md`（章节标题顺序对调，声明以英文版为准） | 相同 |
| 章节顺序 | 概览 → 公开发布 → 任务覆盖 → 统计 → 轨迹 → 仓库结构 → 快速上手 → 格式 → 质量 → 可复现 → 数据获取 → 难度 → 许可 → 联系 | 相同顺序 |
| 任务覆盖表 | `Task ID / 任务 / 类别 / 类型 / 难度¹ / 验证器 / Oracle·NOP` | 相同列式；"难度¹"列如实标为 `—` 并脚注说明未设标签 |
| 统计表 | `Metric · 指标` 两列表 | 相同；数字由脚本派生，并由校验工具比对 |
| 快速上手 | 环境要求 + Release 资产表（含 SHA-256）+ 带中英注释的编号命令 | 相同 |
| 数据卡 | `DATA_CARD.md`（英文权威版）+ `DATA_CARD.zh-CN.md` | 相同 |
| 许可 | 8 节公开数据集许可 + `NOTICE` + `THIRD_PARTY_NOTICES.md` | 相同结构（草稿，待法务确认） |
| 引用 | `CITATION.cff`（cff-version 1.2.0，作者 Tuchong AI Lab）+ BibTeX | 相同 |
| 联系方式 | 邮箱 / AIGC 数据平台 / 组织 三行表 | 相同 |
| 发布说明 | 双语导语 + 资产表（大小、SHA-256）+ 校验 + 验证摘要 + 范围 + 许可 | 发布时采用同一结构，内容取自 `CHANGELOG.md` |
| 社交预览图 | 1280 × 640 深色渐变卡片 | 同一模板，仅替换文案与数字 |

**未照搬的部分及原因**：参考仓库中的 `osworld/`、`trajectories/`、`recordings/` 目录在本数据集中没有对应资产，
因此没有创建空目录或占位章节；`images/` 目录沿用 OSWorld 的做法，用于承载预构建镜像归档。
所有文档只陈述已核实的事实；数据集没有的内容（轨迹、难度、x86_64 验证）均明确写为"无"或"未验证"。

## 2. 发布版本 · Release Version

- 发布 tag：`v1.0.0`，日期 2026-12-23，首个公开版本。
- 任务包版本保持交付时的值，未随发布版本改写：`cad-model` 1.0.0、`618-beauty` 1.0.0、`phone-ad-screen-replacement` 0.1.0。
- 格式版本：Harbor 任务 schema `1.4`；`bundle.json` schema 1；`INDEX.jsonl` 每任务一条记录。
- 源包：以第三次交付的任务包为准（62 个文件）。前两次交付已被替换，不作为发布依据，也未公开。

**相对交付包的改动**（任务负责人已明确批准）：

| 文件 | 交付包 | 发布包 | 原因 |
|---|---|---|---|
| `cad-model/environment/Dockerfile` | `COPY preview.png /app/` | `COPY preview.svg /app/` | 交付包已把 `preview.png` 换成 `preview.svg`，但 Dockerfile 未同步，镜像无法构建 |
| `cad-model/instruction.md` | 含 "The preview's automated `THRU` callout is incorrect." 一句 | 删去这一句 | 新图纸中没有 `THRU` 标注；其后给出的孔规格未改动 |

除这两处和每个任务目录新增的 `README.md`、`task_spec.md` 外，任务文件与交付包逐字节一致（已用逐文件比对确认）。

## 3. 公开任务数 · Public Task Count

**3 个**，即交付包中的全部任务，没有保留或隐藏的任务。

| Task ID | 任务 | 类别 | 指令语言 | 检查数 | 任务包版本 |
|---|---|---|---|---:|---|
| `cad-model` | 角形拉手三维重建 | `cad-modeling` | 英文 | 7 | 1.0.0 |
| `618-beauty` | 618 年中美妆大促长图排版 | `graphic-design` | 中文 | 28 | 1.0.0 |
| `phone-ad-screen-replacement` | 手机广告换屏合成 | `video-editing` | 中文 | 11 | 0.1.0 |

`graphic-design` 为数据集编者标注；另两个类别取自任务元数据（`Hardware / CAD`、`video-editing`）。
`cad-model` 在 Harbor 中的任务名是 `terminal-bench/p1ca-10-48`，与目录名不同，`INDEX.jsonl` 两者都记录。

## 4. 统计 · Statistics

| 指标 | 值 |
|---|---|
| 任务 / 类别 | 3 / 3 |
| 固定验证检查 | 46（7 / 28 / 11） |
| 指令语言 | 英文 ×1、中文 ×2 |
| 验证器变异矩阵 | 42 个声明用例，41 个符合（16/16 · 12/12 · 13/14）；2 个探针 |
| 智能体轨迹 | 0 |
| 难度标签 | 无 |
| Git 跟踪文件 | 110 个，约 61.7 MB；最大文件为任务视频 52,054,743 字节（低于 GitHub 单文件 100 MiB 限制，未使用 LFS） |
| Docker 镜像 | 3 个（`linux/arm64`）；镜像包 540,919,104 字节 |

这些数字由 `tools/build_release.py` 从仓库内容和验证证据计算，写入 `INDEX.jsonl` 与 `bundle.json`；
README、数据卡与本报告中的引用值由 `tools/verify_dataset.py` 比对，不一致即报错。

## 5. 环境与 Harness 支持 · Environment and Harness Support

| 项 | 状态 |
|---|---|
| Harbor 0.31.0 | **已验证**（`uv tool install harbor==0.31.0 --python 3.12`） |
| Harbor 0.27.0 | **已验证**：lint + Oracle + NOP，结果与 0.31.0 一致；其包内容哈希计算与 `harbor/dataset.toml` 一致（证据：`docs/validation/harbor-0.27.0/`） |
| Docker | Docker Engine 29.10.1，`linux/arm64` 容器（宿主为 macOS / Apple Silicon 上的 Docker Desktop） |
| 架构 `linux/arm64` | **已验证**（全部运行证据与镜像归档） |
| 架构 `linux/x86_64` | **未验证**——未构建、未运行；Dockerfile 不含架构专属指令，预期可构建，但本版本不作此声明 |
| 从源码构建 | 需要联网：Docker Hub、`deb.debian.org`、`pypi.org`；apt 包与 `harbor-rewardkit` 传递依赖未固定版本，重建结果可能与归档镜像不同 |
| 智能体接口 | Harbor 内置 `oracle` / `nop` 已验证；用户自有智能体通过 `harbor run -a <agent> -m <model>` 接入，本版本未测试任何模型智能体 |
| 验证器运行方式 | 三任务均为 `environment_mode = "separate"`；`cad-model` 使用 `tests/Dockerfile` 构建的专用验证镜像，其余两个使用任务镜像的新副本 |

## 6. 评测与验证 · Evaluation and Validation

全部在 `linux/arm64` 上完成，针对第三次交付的任务包，证据见 `docs/validation/`。

| 门禁 | 结果 |
|---|---|
| Harbor lint | 3/3 通过（Harbor 0.31.0 与 0.27.0） |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0（7/7、28/28、11/11）；3/3 NOP = 0.0；0 个出错试次 |
| `cad-model` 变异矩阵 | 16/16：尺寸、体积、孔位、倒角等变异均被拒绝；刚体移动与旋转的 Oracle 结果被接受 |
| `618-beauty` 变异矩阵 | 12/12；另 2 个探针 |
| `phone-ad-screen-replacement` 变异矩阵 | 13/14：1 个应拒绝的候选被放行 |
| 任务摘要 | `harbor/dataset.toml` 的摘要等于 Harbor 0.31.0 与 0.27.0 各自计算的包内容哈希 |

**验证器局限（来自交付的验证器，未作修改）**

- `phone-ad-screen-replacement`：容器中音轨起点延迟 0.5 秒的输出得到 `reward = 1.0`，而播放器会晚播音频（采样级延迟会被拒绝）。
- `618-beauty`：验证器不评判设计质量——接近最低尺寸的简陋三栏版式同样得到 1.0。
- `618-beauty`：可选的 LLM 视觉评审默认关闭、不计入奖励，本版本未运行。
- `phone-ad-screen-replacement`：验证器报告中的 `professional_review` 为 `pending`，本版本不包含人工专业评审结果。

**未验证的内容**：任何模型结果或通过率、原生 x86_64、镜像漏洞扫描、法律审查、创意专业视角的结果正确性。

## 7. 轨迹 · Trajectories

**本版本不含智能体轨迹。** 没有任何模型针对这些任务运行过，因此没有 rollout、截图或成功率数据可发布。
仓库中的 `solution/solve.sh` 是程序化的 Oracle 参考解，用于证明任务可解，不是模型轨迹。
README、数据卡与引用说明都如实写明这一点。

## 8. 完整性结果 · Integrity

| 项 | 结果 |
|---|---|
| 校验和清单 | `CHECKSUMS.sha256` 共 103 个条目（102 个入库载荷文件 + 镜像包），含全部 68 个任务文件；逐个文件校验通过。按参考仓库惯例，`README*`、`LICENSE`、`CITATION.cff`、`.gitignore`、顶层 `assets/` 目录与校验文件自身不在覆盖范围内 |
| 镜像包 | `images/TuChong-Terminal-Bench-v1.0.0-images-arm64.tar.zst`，540,919,104 字节，SHA-256 `7d8b5c78253ac498b9c83f94024a2aea06d731ba515315010839bc10d7f83ce7`；含 3 个镜像，ID 与 `images/images.jsonl` 一致；由 `tools/build_image_archive.py` 生成，连续两次构建逐字节相同 |
| 一站式包 | `TuChong-Terminal-Bench-v1.0.0.tar.zst`（仓库 `v1.0.0` + 镜像包，由 `tools/build_oneshot.py` 生成）；其哈希发布在 Release 说明中，因为该包包含本仓库自身 |
| 下载地址 | GitHub Release `v1.0.0`（发布后生效）。**未上传任何镜像站**；Hugging Face / ModelScope / Gitee 需在真实上传并逐字节核对后才会公布 |
| `tools/verify_dataset.py` | 84 项检查 ALL PASS：清单一致性、索引字段、任务文件、摘要、证据、残留扫描、校验和、文档数字 |
| `tools/build_release.py --check` | 通过：生成文件与仓库内容一致，无手工改动 |
| 残留扫描 | 文本文件中无本机路径、临时目录路径、私钥；无 Python 缓存文件 |

## 9. 许可范围 · License Scope

- **`LICENSE`**：8 节公开数据集许可，结构与 OSWorld 的 "Public Demo Dataset License" 一致。
  公开数据免费用于非商业学术研究与评估，不得再分发，须规范引用；商业用途须书面授权。
  发布准备方按任务负责人的两条核心原则代为审阅——公开 Demo 数据可供学术研究使用；更大规模的数据集须经图虫 AI 实验室
  事先书面授权——并据此补全两处表述：第 1 节的范围写明任务输入素材，第 5 节明确更大规模数据的授权要求。
  任务负责人于 2026-12-23 批准发布。这是对照原则的一致性审阅，不是法律意见。
- **覆盖对象**：任务指令、Dockerfile、参考解、验证器、工具、文档、索引与证据。
- **第三方运行时**：镜像中的 Debian 软件包、Python、OpenCASCADE 绑定、Pillow、NumPy、OpenCV、FFmpeg、Reward Kit 及其依赖，
  保留各自许可；`phone-ad-screen-replacement` 镜像中的 FFmpeg 二进制含 GPL 组件。详见 `THIRD_PARTY_NOTICES.md`。
- **任务输入素材与 `cad-model` 来源**：交付包没有说明这些素材的来源与授权；图虫 AI 实验室作为权利人于 2026-12-23 逐项确认，见下表。

| 素材 | 任务 | 确认结果（图虫 AI 实验室，2026-12-23） |
|---|---|---|
| `environment/preview.svg` | `cad-model` | 实验室自制或已获再分发授权 |
| `tests/reference.step` | `cad-model` | 实验室自制或已获再分发授权 |
| `cad-model` 任务包整体 | `cad-model` | 实验室原创任务；`cad-bench` 是早期交付的内部名称 |
| `environment/Media/input1.mp4` | `phone-ad-screen-replacement` | 已获再分发授权，含出镜者的同意 |
| `environment/Media/input2.mp4` | `phone-ad-screen-replacement` | 实验室自制或已获再分发授权（画面与音轨） |
| `environment/input/assets/*.png` | `618-beauty` | 实验室自制或已获再分发授权（图片与渲染文字所用字体） |

- **Harbor 框架**：外部 Apache-2.0 软件，未随仓库分发。

## 10. 独立复现 · Independent Reproduction

**方法**：从一个全新的本地克隆出发（不是发布工作目录），严格按 README Quick Start 的步骤执行。
Harbor 按 README 写明的方式 `uv tool install harbor==0.31.0 --python 3.12` 安装在隔离目录中；
Harbor 0.27.0 在另一个隔离环境中运行。过程中改动过的 Docker 对象仅限本数据集自己的三个任务镜像标签。

| 步骤 | 结果 |
|---|---|
| 1. 全新克隆 | 110 个跟踪文件 |
| 2. 下载镜像包之前 | `shasum -a 256 -c CHECKSUMS.sha256`：102 项 OK，镜像包 1 项"文件不存在"（尚未下载，符合预期）；`tools/verify_dataset.py` ALL PASS，待下载资产标为 pending 而非失败 |
| 3. 下载镜像包之后 | `shasum` 103 项全部 OK；`verify_dataset.py` 84 项 ALL PASS；`tools/build_release.py --check` 通过 |
| 4. 仅凭镜像包恢复镜像 | 解除三个镜像的全部本地标签并确认镜像数据已不在本机 → `zstd -dc … \| docker load` 恢复 3 个镜像 → ID、平台、大小与 `images/images.jsonl` 一致；冒烟测试通过：`/app/preview.svg` 存在且哈希与源文件一致、`OCP` 可导入（Python 3.12.14），Pillow 11.3.0 / NumPy 2.0.2，FFmpeg 7.1.6 / OpenCV 4.12.0 / NumPy 2.2.6 |
| 5. Harbor 0.31.0 参考运行 | lint 3/3 通过；Oracle 1.0（7/7、28/28、11/11）；NOP 0.0；与已提交证据逐字段一致 |
| 6. Harbor 0.27.0 参考运行 | 同上，结果一致 |
| 7. 验证器矩阵重跑 | `cad-model` 16/16、`618-beauty` 12/12（2 个探针、1 项发现）、`phone-ad-screen-replacement` 13/14（1 项发现）；与已提交证据逐用例一致，仅 `recorded_at` 时间戳不同 |
| 8. Harbor 包内容哈希 | 分别调用 0.31.0 与 0.27.0 的 `Packager.compute_content_hash`，三个任务的结果均与 `harbor/dataset.toml`、`INDEX.jsonl` 一致 |
| 9. 一站式包回验 | `TuChong-Terminal-Bench-v1.0.0.tar.zst` 解压到 `TuChong-Terminal-Bench/`，无需额外下载：`shasum` 103 项全部 OK，`verify_dataset.py` 84 项 ALL PASS，内容与 tag 的克隆逐字节一致 |

以上步骤 1–8 在 tag `v1.0.0` 所指向提交的全新克隆上执行；步骤 9 使用由该 tag 构建的一站式包。

**发布准备过程中发现并修正的工具缺陷**（均在本仓库发布前修复，并已重新验证）：

- 校验和的排除规则曾按目录名匹配任意层级，把 `618-beauty` 的 22 张输入素材排除在 `CHECKSUMS.sha256` 之外；现只排除顶层目录。
- `harbor/build.sh` 曾从 `dataset.toml` 读取不带 `v` 前缀的版本号，构建出的镜像标签与清单不符；现改从 `images/images.jsonl` 读取标签。
- 镜像包与一站式包原先没有入库的生成脚本；现由 `tools/build_image_archive.py` 与 `tools/build_oneshot.py` 生成。

**未做的复现**：没有在另一台机器或 x86_64 主机上复现。本轮复现时 Docker 构建缓存仍在，Harbor 自行构建任务镜像时
命中缓存；镜像最初构建时任务层是从空缓存联网构建的，但没有在清空缓存的引擎上重复这一过程。

## 11. 已知问题与未公开资产 · Known Issues and Unpublished Assets

**已知问题**（完整列表见 `docs/KNOWN_LIMITATIONS.md`）

1. 仅在 `linux/arm64` 上验证；原生 x86_64 未验证。
2. 不设难度标签，未做难度校准；没有任何模型评测结果。
3. 只有 3 个任务，不代表终端工作的真实分布。
4. 不含智能体轨迹。
5. 智能体容器默认可联网；`cad-model` 点名了真实的供应商零件号，指令虽禁止联网找模型，但技术上未阻断。
6. `618-beauty` 验证器不评判设计质量。
7. `phone-ad-screen-replacement` 存在音轨起点延迟的误通过。
8. apt 包与部分 Python 传递依赖未固定版本，重建镜像可能与归档不同。
9. `cad-model` 相对交付包有两处经批准的修改（第 2 节）。

**未公开的资产**

- 预构建镜像包与一站式包：作为 GitHub Release 资产发布，不入 Git。
- Harbor 运行输出（`jobs/`、`runs/`）：本地验证产物，已加入 `.gitignore`。
- 前两次交付的任务包：已被替换，不公开。
- 内部评测基础设施、定制数据与服务。

**发布前确认记录**（任务负责人，2026-12-23）

| # | 事项 | 结论 |
|---|---|---|
| 1 | 任务素材授权 | 全部已确认可以公开：实验室自制或已获再分发授权（含视频出镜者的同意） |
| 2 | `cad-model` 任务包来源 | 实验室原创 |
| 3 | `LICENSE` 条款 | 按两条核心原则代为审阅并通过（第 9 节）；未另行取得法律意见 |
| 4 | 仓库名 | 沿用实验室"图虫 + 基准名"的命名方式，有意为之；README 不另加声明 |
| 5 | GitHub Description 与 topics | Description 删去 "multi-step execution trajectories"；topics 不含 `agent-trajectories` |
| 6 | `network_mode` | 保持现状（智能体容器可联网），已在文档中披露 |
| 7 | 镜像站 | 未提供账号，仅发布 GitHub Release |

**发布步骤**：推送 `main` 与 tag `v1.0.0` → 创建 Release 并上传两个资产 → 下载回验 SHA-256 →
设置 Description 与 topics。社交预览图（`assets/social-preview.png`）需在仓库 Settings 中手动上传。
