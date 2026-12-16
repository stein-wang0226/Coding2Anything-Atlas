# Astra Blender · Coding2Anything 制作与评测

[六个案例与操作手册](docs/index.html) · [逐项验收结果](docs/assessment.json) · [研究地图与开源项目](docs/coding2anything.html) · [动画制作详解](docs/blender-pipeline.html)

保留原有四部影片和制作工具。新增六个可独立验收的样例。Agent 根据需求编写 JSON 和适配器，运行时在本地执行已有代码。只改自然语言 brief 不会改模型。

| 案例 | 主文件 | 输入和回读 |
|---|---|---|
| flight | [工程](outputs/flight/flight.blend) · [成片](outputs/flight/flight.mp4) | 重渲第 83 帧、读取关键帧、完整解码原片 |
| trajectory | [CSV](artifacts/trajectory/flight.csv) · [SVG](artifacts/trajectory/trajectory.svg) · [PDF](artifacts/trajectory/trajectory.pdf) | 两套真实相机世界矩阵和焦距，每套 144 帧 |
| arcade | [DXF](artifacts/arcade/arcade.dxf) · [预览](artifacts/arcade/arcade.svg) | 分层实体、两项尺寸和 8 个柱心 |
| pavilion | [IFC4](artifacts/pavilion/pavilion.ifc) · [BLEND](artifacts/pavilion/pavilion.blend) | 从 arcade 配置读柱网，米制构件可解析、可网格化 |
| lantern | [BLEND](artifacts/lantern/shade.blend) · [STL](artifacts/lantern/shade.stl) | 重新导入毫米网格，检查封闭边、方向、外径和高度 |
| showcase | [PPTX](artifacts/showcase/showcase.pptx) · [PDF](artifacts/showcase/showcase.pdf) | 原生文字与图表、内嵌表格、LibreOffice 转档 |

### 在本项目根目录运行

```bash
python3 -B -m c2a list
python3 -B -m c2a verify all
python3 -B -m c2a build all --out work/run1 --report work/run1.json
python3 -B -m c2a verify all --out work/run1
python3 -B -m unittest discover -s tests -v
```

将 all 换成任一案例名即可单独运行。build 拒绝覆盖已有案例及报告，重建要换新路径。默认目录 artifacts/ 已有样例。每个案例先在临时目录生成并回读，成功后交付 spec.json、设计文件、预览和带 SHA-256 的 receipt.json。某一项失败时命令退出码为 1，已通过的案例保留。--report 汇总每个案例的结果与可比较指标。PPT 从同一输出根目录读取 flight、trajectory、pavilion 和 lantern。单独重建 PPT 前要先得到四项依赖。

### 独立验收

[四层检查报告](docs/acceptance.html) · [验收值](docs/acceptance.json) · [独立基准](acceptance/baseline.json) · [目检记录](acceptance/reviews.json)

生成端 verify 继续检查配置和产物自洽。judge 在独立进程读回六种实际案例，预期值单独保存在 acceptance/。视觉检查由程序扫描加有记录的抽样目检组成。已有工程和实测值的适用范围见报告。严格版本不会把缺失或过期的目检算作通过。

```bash
# Additional dependencies for the independent readers
uv pip install --python work/dxf-env/bin/python resvg-py==0.5.0
# Run in a Python environment with Pillow (tested with 12.0.0)
python3 -B -m c2a judge all --report work/judgement.json
python3 -B -m c2a build all --judge --out work/next --report work/next.json
python3 -B -m c2a judge all --out work/next --report work/review-queue.json
```

第三条验收命令在新文件等待目检时返回 2。自动检查失败、明确拒绝或读取出错返回 1，严格验收全部通过返回 0。仅运行自动部分用 judge --automatic，此选项允许 pending，仍会拒绝 fail。build --judge 在逐项交付前执行自动部分，保留 pending 标记。默认 build 和 verify 保持原行为。各次运行请选新报告路径。

新增项目需先根据真实需求单独写基准、明确可测字段和目检项目，再实现原生读取器、反例和预览检查。当前六个案例有专用规则，不能仅换项目名套用。每次变更先检查失败证据，避免用新输出覆盖目标值。

### 换机器时准备环境

已在 Apple Silicon 本机验证。只需查看样例时可直接打开 docs/index.html。安装命令仅用于新环境，已有同名环境时跳过对应步骤。命令行需有 uv、FFmpeg 和 ffprobe。主程序使用 Python 3.10 或以上。下列版本来自本机环境，其他平台需有兼容的二进制包。

```bash
uv venv --python 3.13 work/env
uv pip install --python work/env/bin/python bpy==5.3.1 pillow==13.0.0 numpy==2.5.5 pyyaml==6.0.5
uv venv --python 3.13 work/dxf-env
uv pip install --python work/dxf-env/bin/python ezdxf==1.4.5 pillow==13.0.0
uv venv --python 3.12 work/ifc
uv pip install --python work/ifc/bin/python ifcopenshell==0.9.0.post1 numpy==2.5.5
uv venv --python 3.10 work/plot
uv pip install --python work/plot/bin/python matplotlib==3.10.8 numpy==1.26.4
export C2A_SCIENCE_PYTHON="$PWD/work/plot/bin/python"
```

- 主程序原生使用当前 Python 做绘图，也可像上面这样指定独立环境。其他解释器可用 C2A_FILM_PYTHON、C2A_DESIGN_PYTHON、C2A_ARCHITECTURE_PYTHON、C2A_CAD_PYTHON、C2A_SLIDES_PYTHON 指定绝对路径。建筑预览和相机采集也调用 film 解释器。
- PPT 重建使用 Codex 桌面运行时。C2A_BUNDLE 默认为 ~/.cache/codex-runtimes/codex-primary-runtime/dependencies，需包含 node/bin/node、node/node_modules/@oai/artifact-tool 和 python/bin/python3。C2A_SLIDE_TOOLS 指向演示工具的 container_tools 目录，默认在本机 Codex 插件缓存里查找。另需 Alibaba PuHuiTi 字体、LibreOffice 的 soffice（可设 C2A_OFFICE）和 Poppler 的 pdftoppm。仓库未分发这些依赖。单独运行 verify showcase 仅读已交付文件及依赖，无需安装制稿软件。
- 测试中的 DXF 负例需要 CAD 环境。命令行的进程隔离解决不同 SDK 的版本问题，不提供安全沙箱。只运行已审阅的程序。

### 自定义任务

给 Agent 的示例需求为「复制 lantern 为 lantern48，改成 48 道肋纹，保持外径 228 mm 和高度 160 mm。输出网格和源场景，检查封闭性，保留旧版。」复制 cases/lantern.json 到 cases/lantern48.json，改 ribs 和 brief 后运行 `python3 -B -m c2a build lantern48 --out work/variant`。输出归入 work/variant/lantern48/。改几何要重建，手工调整请另存，直接修改已验收文件会触发哈希校验。

要加新品类，在 [RUNTIMES](c2a/__main__.py) 注册 adapter，增加 c2a/ADAPTER.py 的 build(job, path) 和 verify(job, path)，后者返回可序列化指标或抛出异常。在 cases/ 下新增描述，按需声明 depends。当前案例各自使用一层文件目录，PPT 是暮潮专用版式。参见 [CAD 实现](c2a/cad.py) 和 [失败对照](tests/test_framework.py)。

## 原有 Blender 动画工作台

从根目录运行 `work/env/bin/python -B pipeline/check_projects.py` 可对所有成片项目分别重建一个测试帧、重开 .blend、校验视频。测试帧写入 work/smoke/，不覆盖交付文件。

[打开制作报告](docs/blender-pipeline.html) · [暮潮 II 复现卡](outputs/tidal/tidal_recipe.md) · [Coding2Anything 调研与 71 条文献索引](docs/coding2anything.html)

| 项目 | 成片 | 源文件 |
|---|---|---|
| 暮潮 II | [MP4](outputs/tidal/tidal.mp4) | [独立目录](outputs/tidal/) |
| 暮潮 | [MP4](outputs/flight/flight.mp4) | [独立目录](outputs/flight/) |
| 自注意力 | [MP4](outputs/attention/attention.mp4) | [独立目录](outputs/attention/) |
| 动态雕塑 | [MP4](outputs/kinetic/kinetic.mp4) | [独立目录](outputs/kinetic/) |

每个新项目以唯一的短英文名建目录 outputs/NAME/，配置为 NAME.json，场景模块名由配置的 scene 指定。brief、配置、场景代码、预览、成片、.blend 和验收报告随片存放。共享组件在 pipeline/，工作帧在 work/NAME/，制作报告在 docs/。移动单个片子可以播放 MP4，复渲需要保留公共组件。旧版 flight 和新版 tidal 共享 pipeline/coast.py。

## 低成本运镜模板

在项目根目录让 Codex 使用 `$blender-story`。例如「6 秒横屏，从低机位穿过蓝铜色拱廊，掠过水面，减速抬头看到灯塔。先用六帧检查构图。预算限本机 720p。」配置见 [flight.json](outputs/flight/flight.json)，场景见 [flight.py](outputs/flight/flight.py)。透视路径沿 +Y 飞行，每行依次为时间比例、位置 XYZ、目标 XZ、滚转角度和焦距毫米，目标 Y 为当前位置向前 14 单位。其他方向要修改 [motion.py](pipeline/motion.py)。

在项目根目录下执行以下命令。预览放在独立目录，正式渲染会覆盖同名工程与视频。制作新片时复制配置、改名并按题材更换场景代码。

```bash
work/env/bin/python pipeline/references.py 无人机穿越
work/env/bin/python pipeline/film.py outputs/flight/flight.json --preview
work/env/bin/python pipeline/film.py outputs/flight/flight.json
work/env/bin/python pipeline/audit.py outputs/flight/flight.json
```

首行是可选的本地检索，最多返回三项。索引位于 work/flowith/data/projects.json，默认不提交。若换机可从 [固定版本](https://github.com/flowith-ai/awesome-gpt-6.3-astra/blob/1dd424d66cb6e52defe51ad000e5717389ca0492/data/projects.json) 获取同名文件。离线渲染不需要此索引。

验收记录中的 travel 使用 Blender 场景单位。audit.py 按解码顺序产生从 0 开始的帧号，检查缩小到 160×90 的灰度帧。黑帧指最大灰度低于 6，重复指与前一帧完全一致，突变指平均绝对差超过 12 与中位数四倍中的较大值。静止和剪辑也可能触发提示，需回看确认。影像检测无法证明运动平滑、三维无穿模或美术达标。

在 Codex 中打开项目根目录。本地 Skill 位于 [.agents/skills/blender-story/SKILL.md](.agents/skills/blender-story/SKILL.md)，项目发现入口为 .agents/skills/blender-story。若会话尚未加载 Skill，直接引用文件即可。

## 从提示词开始

将以下文字发给 Codex，或把创作要求写入 [outputs/attention/brief.txt](outputs/attention/brief.txt) 后请 Codex 读取。

> 请使用本项目的 .agents/skills/blender-story/SKILL.md，从 outputs/attention/brief.txt 创建新片，保留已有样片。先给我看四张关键帧。

> 用 $blender-story 做一段 8 秒 9:16 原创抽象动画。由 16 枚铜色和冰蓝色金属环展开成一朵花，再收拢。黑色背景，缓慢运镜，无文字，配轻电子乐。保存为 bloom。

自然语言由 Codex 理解并写入新配置和场景代码。单独修改 outputs/attention/brief.txt 后直接运行旧配置会重放旧片。渲染器本身不调用在线模型。新主题可由 Codex 编写新模块，复杂角色、配音或外部资产需另行制作或提供。

## 复现

在本目录运行，已有 work/env 时跳过前两行。依赖 uv、ffmpeg、ffprobe 和 Python 3.13。当前测试平台为 Apple Silicon，中文样片使用本机 /Library/Fonts 下的 Alibaba-PuHuiTi-Medium.otf 和 Bold 字重。字体未打包，换机时可修改 outputs/attention/attention.py 的 font 函数。

```bash
uv venv --python 3.13 work/env
uv pip install --python work/env/bin/python -r pipeline/requirements.txt
work/env/bin/python pipeline/film.py outputs/attention/attention.json --preview
work/env/bin/python pipeline/film.py outputs/attention/attention.json
work/env/bin/python pipeline/verify.py outputs/attention/attention.json outputs/attention/attention.mp4
work/env/bin/python pipeline/film.py outputs/kinetic/kinetic.json
```

中间帧与合成音乐位于 work/配置名/。预览以 40% 线性分辨率、单次采样生成 .preview.jpg，不覆盖 .blend。完整运行输出 .blend、MP4、12 帧抽样图和 .check.json。只运行自己信任的场景模块。

## 自定义接口

- film.py 管理 Blender Cycles、帧序列、音频合成和验收。配置名是输出文件名，scene 指向同目录的 Python 模块。width、height 用正偶数，fps 用正整数，seconds × fps 需为整数。samples 控制采样数，默认 2，适合示例的自发光材质。
- build(c) 创建摄影机、几何体、材质和动画。可选 overlay(im,c,t) 接收 RGBA 图片与归一化时间，返回最终帧。导出的 .blend 只含三维内容。中文字幕、背景光晕和声音在后期合成。
- [attention.json](outputs/attention/attention.json) 使用三个词、从零开始的查询下标、三个预设缩放分数、三个二维 V 和四个阶段。改词或查询时同步修改 chapters 的字幕。此布局为 16:9 设计。分数经 softmax 后计算加权和，未展示多头拼接或输出投影。
- [kinetic.json](outputs/kinetic/kinetic.json) 是独立的竖屏场景，rings 控制环数。示例提示为“3 秒竖屏，十二枚彩色圆环在暗背景中旋转成动态雕塑”。
- score.py 按时长合成原创立体声。配置增加 audio 字段可使用本地音轨路径（相对运行目录），超长截断，过短补静音。
- verify.py 检查双流编码、帧数、帧率、分辨率、时长并完整解码。成片仍需看抽样图确认构图和内容。

参考与限制见 [sources.md](pipeline/sources.md)。
