# Astra Blender · Coding2Anything 制作与评测工作台

基于本地代码驱动的多领域数字资产生成与独立验收工作台。Agent 根据需求编写结构化参数（JSON）与本地适配器，运行时在隔离解释器中调用原生软件库生成可编辑工程文件，并经回读测量与 SHA-256 清单闭环验收（仅修改自然语言 `brief` 不会自动改变模型）。

---

## 换机恢复

交接版移除了 9 张 PNG 的本机路径，逐张解码核对 RGBA 完全一致。三个案例的文件回执及目检指纹随之更新，保留原目检结论和旧指纹。历史报告记录脱敏前的指纹。

完整克隆后即可读取原生工程、视频和报告。先运行以下命令核查交接快照，再按第三节准备绘图和外部工具。下方三个环境使用原机导出的精确包版本，适用于 Apple Silicon。MCP 的可选安装见下文。

```bash
git clone https://github.com/stein-wang0226/Coding2Anything-Atlas.git
cd Coding2Anything-Atlas
shasum -a 256 -c HANDOFF.sha256
unzip -t acceptance/historical-evidence.zip
uv venv --python 3.13 work/env
uv venv --python 3.13 work/dxf-env
uv venv --python 3.12 work/ifc
for d in env dxf-env ifc; do
  uv pip install --python "work/$d/bin/python" -r "requirements/$d.txt"
done
```

完成第三节的绘图环境配置后，用 `work/plot/bin/python -B -m c2a verify all` 回读六个案例。交接清单覆盖本次快照除清单自身之外的全部 Git 文件。后续改版可检出交接提交再核对。

[历史证据包](acceptance/historical-evidence.zip) 内含 33 个原始文件，保留原相对路径。用 `unzip acceptance/historical-evidence.zip -d work/history` 独立解压。包括两部动画的预览及全片耗时、旧版验收与反例、CAD 修复前后文件、首次轨迹、MCP 场景摘要和 macOS 安装包校验值。历史记录不作为现行验收基准。[MCP 实测记录](docs/assets/mcp/results.json) 与 8 张图已单独入库。虚拟环境、安装包、逐帧缓存、临时调试日志和第三方运行时不随仓库分发。

## HTML 报告导览（共 7 篇）

| 报告入口 | 核心内容 | 配套数据 |
|---|---|---|
| [Code2Video 领域调研](docs/code2video-report.html) | 技术路线与效果比较 | 报告内参考资料 |
| **[制作与评测手册](docs/index.html)**（总入口） | 实现架构全览、6 大领域交互式七步 SOP、6 类原生交付物档案、本地复现与接口分工 | [自检结果](docs/assessment.json) |
| **[四层独立验收实录](docs/acceptance.html)** | 100 倍 CAD 标注偏差故障反例、6 案例 59 个客观字段实测快照、四层判定标准与待审流转 | [四层验收 JSON](docs/acceptance.json) |
| **[Agent Native Software 综述](docs/agent-native-software.html)** | 18 款软件 [CLI/API/SDK 覆盖表](docs/agent-native-software.html#software)、[三类验收代码与漏检反例](docs/agent-native-software.html#cases)、双层接口架构与 [具身智能延伸](docs/agent-native-software.html#embodied) | 98 项参考来源 |
| **[Coding2Anything 研究地图](docs/coding2anything.html)** | 概念边界、代表性开源项目、评测基准、本机两版运镜滑块复验与 71 篇离线文献检索 | 71 篇文献库 |
| **[Blender 工程拆解](docs/blender-pipeline.html)** | 《暮潮》144 帧制作 SOP、交互式 3D 拱门建模画布、144 帧时间轴检查器与《暮潮 II》对照 | [暮潮 II 复现卡](outputs/tidal/tidal_recipe.md) |
| **[样片画廊与画质实验](docs/gallery.html)** | 四部原创动画样片、自注意力材质/光照对比滑块、分镜研究与本地环境指引 | [参考来源](pipeline/sources.md) |

---

## Blender MCP

[功能覆盖与实图](docs/blender-pipeline.html#mcp) · [上游源码](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78)。可选交互入口，原制作环境无需安装 MCP。

macOS 桌面版 Blender 5.3.1 放在 `work/Blender.app` 或 `/Applications/Blender.app`。从项目根目录执行，前三行仅在首次安装时需要。

```sh
git clone https://github.com/ahujasid/mcp-for-blender work/blender-mcp
git -C work/blender-mcp checkout 4cae3ff6fd797c89a04a954a27f837d7dbcebc78
uv sync --directory work/blender-mcp --python 3.11 --frozen --no-dev
python3 tools/start_blender.py
```

启动器打开 flight 的临时副本，仅在当前窗口进程加载插件。等待启动完成，在受信任项目的新 Codex 会话使用 `astra_blender`，或在另一终端独立复测。避免并发编辑。仅限可信本机，插件在 127.0.0.1:9876 接收代码，MCP 客户端的安全模式不能隔离直接连接端口的程序。关闭该 Blender 实例即停止监听。要保留调整请另存副本。

```sh
work/blender-mcp/.venv/bin/python tools/mcp_probe.py
work/env/bin/python tools/bpy_probe.py
```

测试要求副本停在第 72 帧且水平移轴为零。结果写入 `work/mcp-test/`，不会更新报告快照。

## 项目目录结构

```text
astra-blender/
├── c2a/                  # Coding2Anything 调度框架、6 个领域适配器与独立四层判官（c2a/judges/）
├── cases/                # 6 个 C2A 案例的声明式任务配置（JSON，支持 depends 拓扑依赖）
├── artifacts/            # 6 个已验收 C2A 交付物（原生文件、预览图、spec.json、SHA-256 receipt.json）
├── acceptance/           # 独立验收基准（baseline.json）与指纹绑定的目检记录（reviews.json）
├── pipeline/             # Blender 程序化动画流水线（渲染、运镜、合成配乐、视频审计）
├── outputs/              # 4 部独立动画项目（tidal / flight / attention / kinetic），含源码与成片
├── docs/                 # 6 篇离线 HTML 报告、公共样式表 report.css、验收 JSON 与对比素材
├── tests/                # 16 项完整性与负例单元测试（7 项框架 + 9 项独立判官）
├── .agents/skills/       # 本地 Agent Skill（blender-story/SKILL.md）
└── work/                 # 本地隔离虚拟环境（env / dxf-env / ifc / plot）、渲染工作帧与实验副本（不提交）
```

> **目录边界说明**：
> - `outputs/` 保存 4 部完整 Blender 动画项目（含全量 144 帧成片）；`artifacts/` 保存 C2A 框架按统一规范交付并带 SHA-256 回执的 6 类多领域产物。
> - `docs/assessment.json` 记录生成端 `c2a verify` 自检结果；`docs/acceptance.json` 记录解耦后的独立四层 `c2a judge` 验收结果。根目录 `progress.json` 为最近一轮自动化验收状态快照。

---

## 一、Coding2Anything 六类案例与运行

| 案例 | 主交付文件 | 输入与原生回读检查 |
|---|---|---|
| `flight` | [工程](outputs/flight/flight.blend) · [成片](outputs/flight/flight.mp4) | 重渲第 83 帧、核对 5 组相机关键帧、完整解码 144 帧原片 |
| `trajectory` | [CSV](artifacts/trajectory/flight.csv) · [SVG](artifacts/trajectory/trajectory.svg) · [PDF](artifacts/trajectory/trajectory.pdf) | 逐帧回读两套真实相机世界矩阵与焦距（各 144 帧，最大差 0） |
| `arcade` | [DXF](artifacts/arcade/arcade.dxf) · [预览](artifacts/arcade/arcade.svg) | 分层实体（73 个）、原生尺寸标注（7,260 / 21,000 mm）与 8 个柱心 |
| `pavilion` | [IFC4](artifacts/pavilion/pavilion.ifc) · [BLEND](artifacts/pavilion/pavilion.blend) | 复用 `arcade` 柱网转米制，校验 62 个构件解析与三角化网格 |
| `lantern` | [BLEND](artifacts/lantern/shade.blend) · [STL](artifacts/lantern/shade.stl) | 重导入毫米网格，检查流形封闭边、法向、外径（228 mm）与高度（160 mm） |
| `showcase` | [PPTX](artifacts/showcase/showcase.pptx) · [PDF](artifacts/showcase/showcase.pdf) | 4 页原生可编辑文字与折线图、内嵌工作簿核对、LibreOffice 转档 |

### 常用运行命令（在项目根目录执行）

```bash
python3 -B -m c2a list
python3 -B -m c2a verify all
python3 -B -m c2a build all --out work/run1 --report work/run1.json
python3 -B -m c2a verify all --out work/run1
python3 -B -m unittest discover -s tests -v
```

- 将 `all` 替换为任一案例名即可单独执行。`build` 拒绝覆盖已有案例目录及报告文件，重建须指定新路径。
- 每个案例先在临时目录生成并回读，全部通过后才原子交付 `spec.json`、设计文件、预览和带 SHA-256 的 `receipt.json`；任一项失败返回退出码 `1`，已通过案例保留。
- `showcase` 依赖同一输出根目录下的 `flight`、`trajectory`、`pavilion` 与 `lantern`，单独重建前须先备齐这四项。

### 自定义改稿与扩展新品类

- **参数变体示例**：复制 `cases/lantern.json` 为 `cases/lantern48.json`，修改 `ribs` 为 `48` 并同步更新 `brief`，然后执行：
  ```bash
  python3 -B -m c2a build lantern48 --out work/variant
  python3 -B -m c2a verify lantern48 --out work/variant
  ```
  改几何需重建；手工调整原生文件请另存，直接改动已验收文件会触发哈希校验拦截。
- **扩展新领域**：在 [c2a/__main__.py](c2a/__main__.py) 的 `RUNTIMES` 注册适配器，实现 `c2a/<adapter>.py` 的 `build(job, path)` 与 `verify(job, path)`，在 `cases/` 下新增配置并按需声明 `depends`。参考 [c2a/cad.py](c2a/cad.py) 与 [tests/test_framework.py](tests/test_framework.py)。

---

## 二、独立四层验收（`c2a judge`）

[四层验收报告](docs/acceptance.html) · [验收快照](docs/acceptance.json) · [独立基准](acceptance/baseline.json) · [目检记录](acceptance/reviews.json) · [判官测试](tests/test_judges.py)

生成端 `verify` 检查配置与交付物自洽；独立 `judge` 在隔离进程中回读 6 类原生文件，将 59 个实测字段与单独保存的 `acceptance/baseline.json` 对照，并结合视觉自动扫描（`resvg-py` 栅格化 / 亮度标准差 / 重复页 / 视频黑帧）与指纹绑定的抽样目检（`acceptance/reviews.json`）。严格模式下，缺失或指纹过期的目检不会判作通过。

```bash
# 对当前已交付 artifacts/ 执行严格四层验收
python3 -B -m c2a judge all --report work/judgement.json

# 仅执行自动层（允许视觉目检为 pending，仍拦截 fail）
python3 -B -m c2a judge all --automatic

# 全量重建并在交付前串联自动判官，再生成待目检队列
python3 -B -m c2a build all --judge --out work/next --report work/next.json
python3 -B -m c2a judge all --out work/next --report work/review-queue.json
```

- **退出码**：`0` = 四层全部通过；`1` = 自动检查失败、明确拒绝或读取报错；`2` = 自动层通过、仅余新版本目检待审（命令行参数错误亦可能返回 `2`，请核对报告文件）。
- 新增独立验收案例须先依据真实需求编写基准与可测字段，再补充原生读取器、视觉检查与负例测试，避免直接用新输出覆盖目标值。

---

## 三、跨机环境准备

已在 Apple Silicon 本机验证。仅需浏览成果与报告可直接打开 [docs/index.html](docs/index.html)。跨机重建需具备 `uv`、`ffmpeg`、`ffprobe` 与 Python 3.10+（已有同名虚拟环境可跳过对应行）：

```bash
uv venv --python 3.13 work/env
uv pip install --python work/env/bin/python bpy==5.3.1 pillow==13.0.0 numpy==2.5.5 pyyaml==6.0.5

uv venv --python 3.13 work/dxf-env
uv pip install --python work/dxf-env/bin/python ezdxf==1.4.5 pillow==13.0.0 resvg-py==0.5.0

uv venv --python 3.12 work/ifc
uv pip install --python work/ifc/bin/python ifcopenshell==0.9.0.post1 numpy==2.5.5

uv venv --python 3.10 work/plot
uv pip install --python work/plot/bin/python matplotlib==3.10.8 numpy==1.26.4
export C2A_SCIENCE_PYTHON="$PWD/work/plot/bin/python"
```

- **解释器覆盖**：默认用当前 Python 运行绘图与 `judge` 视觉扫描（需含 Pillow，已测 12.0.0）；也可通过 `C2A_FILM_PYTHON`、`C2A_DESIGN_PYTHON`、`C2A_ARCHITECTURE_PYTHON`、`C2A_CAD_PYTHON`、`C2A_SLIDES_PYTHON`、`C2A_SCIENCE_PYTHON` 指定绝对路径。
- **PPT 重建依赖**：需 Codex 桌面运行时（`C2A_BUNDLE` 默认 `~/.cache/codex-runtimes/codex-primary-runtime/dependencies`，含 `node`、`@oai/artifact-tool`、`python3`）、`C2A_SLIDE_TOOLS`、`Alibaba PuHuiTi` 字体、LibreOffice `soffice`（可设 `C2A_OFFICE`）和 Poppler `pdftoppm`。单独执行 `verify showcase` 或 `judge showcase` 仅读取交付物，无需制稿运行时。
- **安全提醒**：独立子进程用于隔离不同 SDK 版本冲突，不构成安全沙箱，仅运行已审阅的本地代码。

---

## 四、Blender 程序化动画工作台（`pipeline/` + `outputs/`）

从根目录执行 `work/env/bin/python -B pipeline/check_projects.py` 可对全部四部动画分别重建测试帧、重开 `.blend` 并校验视频（写入 `work/smoke/`，不覆盖成品）。

| 动画项目 | 成片 | 独立项目目录 | 说明 |
|---|---|---|---|
| 暮潮 II | [tidal.mp4](outputs/tidal/tidal.mp4) | [outputs/tidal/](outputs/tidal/) | 同镜头细化版，含 [复现卡](outputs/tidal/tidal_recipe.md) |
| 暮潮 | [flight.mp4](outputs/flight/flight.mp4) | [outputs/flight/](outputs/flight/) | 6 秒海岸拱廊低成本运镜模板（与 `tidal` 共享 [coast.py](pipeline/coast.py)） |
| 自注意力 | [attention.mp4](outputs/attention/attention.mp4) | [outputs/attention/](outputs/attention/) | 12 秒 16:9 中文科普动画（演示单头注意力查询与加权求和） |
| 动态雕塑 | [kinetic.mp4](outputs/kinetic/kinetic.mp4) | [outputs/kinetic/](outputs/kinetic/) | 3 秒 9:16 竖屏 12 枚彩色圆环抽象雕塑 |

### 运镜模板与 Agent Skill（`$blender-story`）

本地 Skill 位于 [.agents/skills/blender-story/SKILL.md](.agents/skills/blender-story/SKILL.md)。向 Codex 提供自然语言需求时（如写入 [outputs/attention/brief.txt](outputs/attention/brief.txt) 或直接对话），由 Agent 负责写入独立目录 `outputs/<NAME>/` 下的配置与场景脚本。

```bash
# 可选：按关键词检索本地 Flowith 元数据（离线渲染不依赖此索引）
work/env/bin/python pipeline/references.py 无人机穿越

# 先出 40% 分辨率、1 采样构图预览（不覆盖 .blend）
work/env/bin/python pipeline/film.py outputs/flight/flight.json --preview

# 正式全量渲染 + 音频合成 + 编码验证 + 异常帧审计
work/env/bin/python pipeline/film.py outputs/flight/flight.json
work/env/bin/python pipeline/audit.py outputs/flight/flight.json
```

> 示例提示词：
> - 「请使用 `.agents/skills/blender-story/SKILL.md`，从 `outputs/attention/brief.txt` 创建新片，保留已有样片，先给我看四张关键帧。」
> - 「用 `$blender-story` 做一段 8 秒 9:16 原创抽象动画：16 枚铜色和冰蓝色金属环展开成花再收拢，黑底缓慢运镜，无文字，配轻电子乐，保存为 `bloom`。」

### 动画接口与验收说明

- **[pipeline/film.py](pipeline/film.py)**：管理 Cycles 渲染、逐帧后期、配乐封装与验收。配置名决定输出前缀，`scene` 指向同目录 Python 模块；`width`/`height` 为正偶数、`fps` 为正整数、`seconds × fps` 为整数。
- **场景契约**：`build(c)` 构建摄影机、几何与关键帧；可选 `overlay(im, c, t)` 叠加中文字幕、光晕或进度条（导出的 `.blend` 仅含三维内容；中文字体默认使用本机 `/Library/Fonts` 下的 `Alibaba-PuHuiTi`）。
- **[pipeline/motion.py](pipeline/motion.py)**：透视相机默认沿 `+Y` 飞行，每行关键帧为 `[fraction, x, y, z, targetX, targetZ, rollDeg, lensMM]`（目标 Y 为当前位置向前 14 单位）。
- **[pipeline/score.py](pipeline/score.py)**：按时长合成原创立体声 WAV；若配置指定 `audio` 路径则使用本地音轨（超长截断、不足补静音）。
- **[pipeline/verify.py](pipeline/verify.py) & [pipeline/audit.py](pipeline/audit.py)**：`verify.py` 校验双流编码、帧数、分辨率与全量解码；`audit.py` 在 160×90 灰度帧上筛查黑帧（最大灰度 < 6）、重复帧与亮度突变（平均绝对差超过 `max(12, 4 × 中位数)`）。

更多制作参考与许可说明见 [pipeline/sources.md](pipeline/sources.md)。
