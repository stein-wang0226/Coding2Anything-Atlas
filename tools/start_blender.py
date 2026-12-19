"""Launch a disposable desktop copy, without changing Blender preferences."""
import shutil
import socket
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"


def enable():
    import sys
    import bpy
    sys.path.insert(0, str(WORK / "blender-mcp"))
    import addon
    addon.register()
    bpy.app.timers.unregister(addon._addon_update_check_on_startup)
    bpy.context.scene.frame_set(72)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False


def launch():
    with socket.socket() as check:
        check.bind(("127.0.0.1", 9876))
    target = Path(tempfile.mkdtemp(dir=WORK)) / "flight.blend"
    shutil.copyfile(ROOT / "outputs/flight/flight.blend", target)
    binary = "Blender.app/Contents/MacOS/Blender"
    app = next(p / binary for p in (WORK, Path("/Applications")) if (p / binary).exists())
    subprocess.run([app, "--factory-startup", "--disable-autoexec", target,
                    "--python", Path(__file__).resolve()], check=True)


if __name__ == "__main__":
    import sys
    enable() if "bpy" in sys.modules else launch()
