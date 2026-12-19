"""Exercise the configured MCP server against the disposable flight copy."""
import asyncio
import base64
import json
import time
import tomllib
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

OUT = Path("work/mcp-test")
ROWS = []


async def call(session, tool, **args):
    start = time.perf_counter()
    result = await session.call_tool(tool, args)
    elapsed = round(time.perf_counter() - start, 3)
    first = result.content[0]
    value = getattr(first, "text", "")
    print(tool, elapsed, value[:180], flush=True)
    if result.isError or (tool == "execute_blender_code" and "successfully" not in value):
        raise RuntimeError(value)
    ROWS.append(dict(tool=tool, seconds=elapsed, **args))
    return result.content


async def capture(session, name, mode="camera", shading="solid"):
    blocks = await call(session, "look", mode=mode, shading=shading, max_size=512)
    data = next(item.data for item in blocks if item.type == "image")
    (OUT / f"mcp-{name}.png").write_bytes(base64.b64decode(data))


async def change(session, shift):
    code = f"""import bpy
s = bpy.context.scene
assert s.frame_current == 72 and len(s.objects) == 3
assert '/work/tmp' in bpy.data.filepath and bpy.data.filepath.endswith('/flight.blend')
c = s.camera.data
assert abs(c.lens - 22.14308548) < 0.001
c.shift_x = {shift}
print(s.frame_current, len(s.objects), c.lens, c.shift_x)"""
    result = await call(session, "execute_blender_code", code=code)
    ROWS[-1]["state"] = result[0].text


async def probe(session):
    await session.initialize()
    tools = [t.name for t in (await session.list_tools()).tools]
    info = await call(session, "get_scene_info")
    (OUT / "scene.txt").write_text(info[0].text)
    await call(session, "execute_blender_code",
               code="import bpy; assert bpy.context.scene.camera.data.shift_x == 0")
    await change(session, 0)
    await capture(session, "viewport", "viewport")
    await capture(session, "base")
    try:
        await change(session, 0.1)
        await capture(session, "offset")
    finally:
        await change(session, 0)
    await capture(session, "reset")
    await capture(session, "render", shading="rendered")
    (OUT / "mcp.json").write_text(json.dumps(dict(tools=tools, calls=ROWS), indent=2))


async def main():
    OUT.mkdir(exist_ok=True)
    config = tomllib.loads(Path(".codex/config.toml").read_text())
    params = StdioServerParameters(**config["mcp_servers"]["astra_blender"])
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await probe(session)


if __name__ == "__main__":
    asyncio.run(main())
