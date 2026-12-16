# Blender 动画工作台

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
