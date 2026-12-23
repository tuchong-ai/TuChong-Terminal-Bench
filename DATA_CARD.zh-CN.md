# 数据卡（Data Card · 中文版）

> **说明**：本文件是 [`DATA_CARD.md`](DATA_CARD.md) 的中文译本，供中文读者阅读参考。英文原版为权威记录（canonical）；如两版存在出入，以英文版为准。

## 数据集概览

- **名称**：TuChong-Terminal-Bench v1.0.0 — 公开版本（`tuchong-ai/tuchong-terminal-bench`）
- **规模**：3 个任务，3 个类别，共 46 项验证检查（7 / 28 / 11）。不含智能体轨迹。
- **格式**：`harbor/tasks/` 下的 Harbor 原生任务包（`task.toml`、`instruction.md`、`environment/`、`solution/`、`tests/`），以及数据集清单、索引、摘要与验证证据。
- **类别**：`cad-modeling`（1）、`graphic-design`（1）、`video-editing`（1）。
- **任务类型**：依据工程图纸重建零件的三维模型；在可见性与配对约束下排版促销长图；带透视跟踪与同步音频的绿幕视频合成。
- **环境**：三个 Docker 镜像，基于摘要固定的 `python:3.12` 基础镜像（Debian 12 或 13）构建，Python 包版本固定。已验证架构：`linux/arm64`。
- **验证器**：在独立容器中对收集到的交付物判分的确定性 Python 验证器；全部检查通过得 1.0。
- **来源**：由作者以 Harbor 任务格式交付给图虫 AI 实验室的任务包（第三次交付）。交付包没有记录任务输入素材的来源；图虫 AI 实验室已于 2026-12-23 确认这些素材为实验室自制或已获再分发授权，见[许可与第三方内容](#许可与第三方内容)。
- **许可**：TuChong-Terminal-Bench 1.0 Public Dataset License——免费用于非商业学术研究与评估，不得再分发，须规范引用；商业用途需另行书面授权。
- **发布**：tag `v1.0.0`，2026-12-23；任务包版本 `1.0.0`（`cad-model`、`618-beauty`）与 `0.1.0`（`phone-ad-screen-replacement`）。

## 数据集描述

TuChong-Terminal-Bench 评测终端智能体——通过命令行完成任务的模型——完成可执行专业任务的能力，交付物可被客观检查：一个 STEP 三维模型、一份以渲染方式描述的版面、一支合成视频。每个任务都是自包含的 Harbor 任务包。智能体读取 `instruction.md`，在任务容器中利用给定的素材与工具工作，并须把交付物留存在声明的路径。验证器只读取该交付物（以及任务冻结的输入素材），给出通过或不通过。

三个任务在智能体需要产出什么、以及结果如何被检查上各不相同，这也是验证器规模不同的原因（7、28、11 项检查）。检查数量描述的是验证器结构，而不是任务难度。

## 预期用途

- **适用范围**：以非商业目的对终端智能体与模型进行学术研究与评测；研究任务、环境与验证器设计；复现参考运行。
- **不适用范围**：商业用途、商业模型训练或评测、企业内部评测、再分发，以及在未做难度校准（本版本没有）的情况下用作排行榜。
- **本版本不作为训练数据**：不含智能体轨迹。Oracle 解是程序化参考解，不是模型 rollout。

## 任务构成

| Task ID | 任务 | 类别 | 指令语言 | 验证检查数 | 智能体超时 | Oracle / NOP |
|---|---|---|---|---:|---:|---|
| `cad-model` | 角形拉手三维重建（Angled Pull Handle Reconstruction） | `cad-modeling` | 英文 | 7 | 7200 s | 1.0 / 0.0 |
| `618-beauty` | 618 年中美妆大促长图排版（618 Beauty Promo Long-Image Layout） | `graphic-design` | 中文 | 28 | 600 s | 1.0 / 0.0 |
| `phone-ad-screen-replacement` | 手机广告换屏合成（Phone Ad Screen Replacement） | `video-editing` | 中文 | 11 | 7200 s | 1.0 / 0.0 |

- **`cad-model`** —— 输入：一张参考图纸（`preview.svg`，含正交视图、局部剖视和两张三维渲染图的矢量图）。交付物：`/app/out.step`。
  工具：Python 3.12 与 OpenCASCADE 绑定（`cadquery-ocp` 7.9.3.1.1）。验证器将提交的实体
  与参考实体在质量属性与探针点上进行比较。
- **`618-beauty`** —— 输入：任务定义、素材清单与 22 个 PNG 素材（19 项必需元素、3 项可选），
  以及一个场景渲染器。交付物：800 × 1600 px 画布的 `/app/output/scene.json`。
  工具：Python 3.12 与 Pillow、NumPy。验证器检查 19 项可见性/尺寸/唯一性约束与 9 项配对距离。
- **`phone-ad-screen-replacement`** —— 输入：一条办公室底片（4096 × 2160，9.14 s）与一条带音频的
  手机广告（1280 × 548，15.47 s）。交付物：`/workspace/output/output.mp4`。
  工具：Python 3.12 与 FFmpeg 7.1.6、OpenCV 4.12、NumPy。验证器检查交付规格、合成画面与音频。

逐任务摘要、超时、交付物与参考结果见 `INDEX.jsonl`；任务详情见各 `harbor/tasks/<task_id>/task_spec.md`。

## 数据收集

本数据集由以 Harbor 任务格式编写的任务包组装而成；仓库增加了打包、文档、索引与验证证据。关于任务输入素材，从文件本身可以确认的事实如下：

| 素材 | 观察到的事实 | 交付包中未记录的内容 |
|---|---|---|
| `cad-model/environment/preview.svg` | 标题为 "STEP engineering drawing" 的矢量图（1050 × 525），含主视图、安装面视图、右视图、安装脚局部剖视、中文标注和两张内嵌三维渲染图。无第三方水印。它取代了早期交付中带水印的供应商图纸 `preview.png`。 | 图纸的来源，以及渲染图所用模型的来源。 |
| `cad-model/tests/reference.step` | STEP 文件；文件头记录由 "TianGong" 软件于 2026-05-03 生成。验证器注释称其为供应商模型。 | 是内部建模还是取自供应商。 |
| `cad-model` 任务包整体 | 该包的一次早期交付将任务命名为 `cad-bench/p1ca-10-48`（任务 schema 1.1）；本次发布的包命名为 `terminal-bench/p1ca-10-48`（schema 1.4），其验证器报告中的工具名仍为 `cad-bench`。 | 该任务由图虫 AI 实验室原创，还是源自某个已有 benchmark。 |
| `phone-ad-screen-replacement/…/input1.mp4` | 办公室镜头，含一名演员与一块绿幕显示器；容器标签 `vid:v036dag10064cvknnr2ljhtfp3617peg`。 | 来源与许可；出镜人物的同意。 |
| `phone-ad-screen-replacement/…/input2.mp4` | 手机广告，带立体声音轨；容器创建时间 2026-01-06。 | 视频素材与音频的来源和许可。 |
| `618-beauty/environment/input/assets/*.png` | 22 个不含嵌入元数据的 PNG 素材：1 张主视觉、3 张商品图、2 个装饰形状、1 个行动号召横幅与 15 张渲染文字图。 | 图片的来源；渲染文字所用字体。 |

图虫 AI 实验室已于 2026-12-23 确认：上表全部任务素材为实验室自制或已获再分发授权，`cad-model` 为实验室原创任务。

素材清单 `assets.json` 列出每个素材的种类、描述与文字。验证器要求 19 个素材；3 个为可选（两个装饰形状与一条副标题）。

除办公室底片中可见的出镜人物外，任务不含任何个人数据。数据集中不含凭据、私有地址或内部 URL（由 `tools/verify_dataset.py` 检查）。

## 任务构建

- 每个任务由指令、环境、Oracle 解与验证器构成，成功条件由验证器定义：当且仅当全部检查通过时奖励为 1.0。
- 指令说明交付物、约束以及结果的衡量方式。两条指令为中文，一条为英文。
- 任务在交付之前如何被筛选、编写与评审的过程，在交付包中没有记录，本数据卡不作描述。

## 环境设计

- 每个任务以 Dockerfile 定义环境，基础镜像以摘要固定，Python 包版本固定。apt 软件包与 `harbor-rewardkit` 的传递依赖未固定。
- 环境无状态：全部输入在构建时写入镜像。`phone-ad-screen-replacement` 在构建过程中依据 `inputs.sha256` 校验素材。容器启动后没有初始化步骤，也没有随机性。
- 验证器在独立容器中运行：`cad-model` 使用专用镜像，其余两个任务使用任务镜像的新副本。
- 没有任务限制网络访问；智能体容器使用 Harbor 默认的公网网络。
- 细节与观察到的软件包版本见 [`docs/ENVIRONMENT_BUILD.md`](docs/ENVIRONMENT_BUILD.md)。

## 验证方法

- 每个验证器都有固定的检查清单与二值奖励。交付物缺失按不通过处理。没有部分得分。
- `cad-model`：质量属性在 0.5% 以内，并与参考实体做与姿态无关的探针匹配（表面偏移 0.20 mm；固定的孔内探针点）。
- `618-beauty`：逐元素的露出比例、可见像素面积与最低高度，每个必需元素恰好出现一次，以及最近锚点配对距离。
- `phone-ad-screen-replacement`：容器、视频、音频与时长规格；可解码性与画面连续性；去绿幕、场景保持、广告按序出现在屏幕内，以及音频与广告对应时间一致。
- 规格与逐任务检查清单见 [`docs/VERIFIER_SPEC.md`](docs/VERIFIER_SPEC.md)。

## 数据质量

**本版本已验证**（证据见 `docs/validation/`，全部在 `linux/arm64` 上使用 Harbor 0.31.0 完成；lint 与 Oracle / NOP 运行已在干净克隆中使用 Harbor 0.27.0 重复，结果一致）：

| 检查 | 结果 |
|---|---|
| Harbor lint | 3/3 任务通过 |
| Harbor Oracle / NOP | 3/3 Oracle = 1.0（7/7、28/28、11/11）；3/3 NOP = 0.0；0 个出错试次 |
| 验证器变异矩阵 | 42 个声明用例中 41 个符合声明预期：`cad-model` 16/16、`618-beauty` 12/12、`phone-ad-screen-replacement` 13/14 |
| 矩阵发现 | 1 处误通过（`phone-ad-screen-replacement`：音轨起点延迟）；1 处能力边界（`618-beauty`：不评判设计质量） |
| 任务摘要 | `harbor/dataset.toml` 的摘要与三个任务的 Harbor 包内容哈希一致 |
| 数据集完整性 | `tools/verify_dataset.py` ALL PASS：索引、清单、摘要、证据与校验和一致 |
| 残留扫描 | 文本文件中没有本机用户路径、私钥或 Python 缓存 |
| 可重复性 | 环境、Oracle 解与验证器均无随机性；在临时副本与发布仓库中重复执行 Oracle 与 NOP 运行，奖励一致 |

**实验性、默认关闭**：`618-beauty` 的可选 LLM 视觉评审（`L2D_VISUAL_JUDGE=1`）。它不计入奖励，本版本未运行、未验证。

**本版本未验证：**

- 任何模型结果、通过率或难度测量。未评测任何智能体。
- 原生 `x86_64` 运行时。镜像仅在 `linux/arm64` 上构建与运行。
- 对任务质量的专业或创意评审。`phone-ad-screen-replacement` 的验证器报告将 `professional_review` 标记为待定；不包含任何评审结果。
- 独立的法律审查。任务素材的权利已由图虫 AI 实验室确认；`LICENSE` 条款已按权利人声明的原则做过一致性审阅，并于 2026-12-23 获准发布，这不构成法律意见。
- 镜像的容器漏洞扫描。
- 在自动检查之外，`618-beauty` 与 `phone-ad-screen-replacement` 的结果是否符合创意专业人员的正确标准。

## 字段与泄漏边界

- 面向智能体的提示词是 `instruction.md`。评测时不要把其他任务文件提供给智能体。
- `tests/` 与 `solution/` 永远不会被复制到智能体容器中。
- `618-beauty/environment/output/` 中有一份设计师参考排版，它不在镜像中，验证器也不使用它。
- `INDEX.jsonl` 与 `bundle.json` 中的哈希与摘要供评测工具使用，不打算作为模型输入。
- 不应把本仓库提供给被评测的智能体：其中包含 Oracle 解与验证器程序。

## 难度校准披露

**不设难度标签。未进行校准。** 任务包未声明难度，本版本也不指定难度。未开展多模型评测。见 [`docs/DIFFICULTY_CALIBRATION.md`](docs/DIFFICULTY_CALIBRATION.md)。

## 许可与第三方内容

- 任务内容、验证器、环境定义、索引、证据与文档：图虫 AI 实验室专有；公开版本授权用于非商业学术研究与评估（见 `LICENSE`）。
- 镜像中的第三方运行时软件（Debian 软件包、Python、OpenCASCADE 绑定、Pillow、NumPy、OpenCV、FFmpeg 及 Reward Kit 与其依赖）保留各自许可；FFmpeg 二进制包含 GPL 授权组件。见 `THIRD_PARTY_NOTICES.md`。
- 任务输入素材（参考图纸、参考实体、视频与音频、图片素材与字体）为实验室自制或已获再分发授权，`cad-model` 为实验室原创任务（图虫 AI 实验室于 2026-12-23 确认）；见 `THIRD_PARTY_NOTICES.md`。
- Harbor 框架是外部的 Apache-2.0 软件，未随仓库分发。

## 已知局限

- 仅在 `linux/arm64` 上验证；原生 `x86_64` **未经验证**。
- 不设难度标签；未进行校准。未评测任何模型。
- 仅三个任务；不代表终端工作的真实分布。
- 不含智能体轨迹。
- 智能体容器可以联网；`cad-model` 点名了一个真实的供应商零件号，尽管指令禁止，智能体仍可能尝试获取供应商的 CAD 模型。
- `cad-model`：相对交付包有两处经任务负责人批准的修改（`Dockerfile` 改为复制 `preview.svg`；指令中删去了关于 `THRU` 标注的一句话）。
- `618-beauty`：自动验证器不评判设计质量；简陋的最小化版式也能通过。
- `phone-ad-screen-replacement`：音轨起点延迟的输出能通过音频检查；仅有自动评审。
- 重新构建的镜像可能与归档镜像不同（apt 软件包与传递依赖未固定）。
- 完整列表见 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)。

## 版本信息

- **v1.0.0**（2026-12-23）：首个公开版本。任务包版本：`cad-model` 1.0.0、`618-beauty` 1.0.0、`phone-ad-screen-replacement` 0.1.0。基于第三次交付的任务包构建。任务文件按交付原样发布，仅 `cad-model` 有两处经任务负责人批准的修改（`Dockerfile` 改为复制 `preview.svg`；指令中删去了关于 `THRU` 标注的一句话）；每个任务目录新增了 `README.md` 与 `task_spec.md`。
- Schema 版本：Harbor 任务 schema `1.4`；`bundle.json` schema 1；`INDEX.jsonl` 每个任务一条记录。
- Release 资产：预构建的 `linux/arm64` 镜像包与一站式完整包；SHA-256 见 `CHECKSUMS.sha256`、`bundle.json` 与 Release 说明。见 `CHANGELOG.md`。
