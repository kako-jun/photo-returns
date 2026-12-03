"""src-tauri/icons/icon-source.svg から全アプリアイコンを再生成する。

実行: uv run --with cairosvg --with pillow python3 scripts/gen_app_icon.py
各サイズを SVG から直接レンダリングする（拡大・縮小コピーはしない）。
"""
import io
import struct
from pathlib import Path

import cairosvg
from PIL import Image

ICONS = Path(__file__).resolve().parent.parent / "src-tauri" / "icons"
SVG = ICONS / "icon-source.svg"


def render(size: int) -> bytes:
    png = cairosvg.svg2png(url=str(SVG), output_width=size, output_height=size)
    # Tauri は RGBA PNG を要求する（不透明のまま alpha チャンネルを付ける）
    buf = io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGBA").save(buf, "PNG")
    return buf.getvalue()


def write_png(name: str, size: int) -> None:
    (ICONS / name).write_bytes(render(size))


def write_ico(sizes) -> None:
    pngs = [render(s) for s in sizes]
    head = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries, body = b"", b""
    for s, p in zip(sizes, pngs):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(p), offset)
        offset += len(p)
        body += p
    (ICONS / "icon.ico").write_bytes(head + entries + body)


def write_icns() -> None:
    # PNG 格納型: (type, pixel size)。@2x 型も実ピクセルサイズで直接レンダリング
    types = [
        (b"ic07", 128), (b"ic08", 256), (b"ic09", 512), (b"ic10", 1024),
        (b"ic11", 32), (b"ic12", 64), (b"ic13", 256), (b"ic14", 512),
    ]
    body = b""
    for t, s in types:
        p = render(s)
        body += t + struct.pack(">I", len(p) + 8) + p
    (ICONS / "icon.icns").write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main() -> None:
    write_png("icon.png", 1024)
    write_png("32x32.png", 32)
    write_png("128x128.png", 128)
    write_png("128x128@2x.png", 256)
    write_ico([16, 24, 32, 48, 64, 128, 256])
    write_icns()
    # Windows ストア系ロゴ
    for p in ICONS.glob("Square*Logo.png"):
        s = int(p.name[len("Square"):].split("x")[0])
        p.write_bytes(render(s))
    write_png("StoreLogo.png", 50)


if __name__ == "__main__":
    main()
