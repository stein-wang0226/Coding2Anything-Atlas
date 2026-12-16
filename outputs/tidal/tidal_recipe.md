# 暮潮 II · 复现卡

使用项目根目录的 `work/env/bin/python`，在项目根执行。需 bpy 5.3.1、Pillow、NumPy、ffmpeg 和 ffprobe。重跑覆盖同名输出。原版 flight 的镜头与采样预算保持不变。

1. 从 [Afterlight](https://github.com/flowith-ai/awesome-gpt-6.3-astra/blob/main/skills/gpt-6-3-astra-cases/recipes/dimillian-361417.md) 提取光影优先的设计思路。从 [高圆寺](https://github.com/flowith-ai/awesome-gpt-6.3-astra/blob/main/skills/gpt-6-3-astra-cases/recipes/norio-871262.md) 提取结构细节、环境道具和镜头检查。均为方法借鉴，不包含原案例素材或原作者代码。
2. [tidal.json](tidal.json) 的 brief 是本片自拟提示，camera 是原版五组摄影机关键帧。运行器加载 tidal.py，复用 pipeline/coast.py 与 pipeline/motion.py。只改文字不会触发自动建模。
3. 先检查灯具与柱面是否相交、拱券是否闪烁、灯塔是否被帆船遮挡。确认后再执行正式渲染与解码检查。

```sh
work/env/bin/python pipeline/film.py outputs/tidal/tidal.json --preview
work/env/bin/python pipeline/film.py outputs/tidal/tidal.json
work/env/bin/python pipeline/audit.py outputs/tidal/tidal.json
```

最终主文件为 tidal.blend、tidal.mp4、tidal.jpg、tidal.audit.json。后期辉光与音轨在 Blender 场景之外。重建同类作品依赖提示与设计判断，复渲本片则使用配置和代码。不同环境不保证逐像素一致。
