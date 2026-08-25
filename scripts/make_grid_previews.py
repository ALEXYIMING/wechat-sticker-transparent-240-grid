#!/usr/bin/env python3
"""Create light/dark previews for a transparent 3x3 master and its 500 PNGs."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--master", type=Path, required=True)
    parser.add_argument("--dir-500", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()

    master = Image.open(args.master).convert("RGBA")
    files = sorted(args.dir_500.glob("*.png"))
    if len(files) != 9:
        raise ValueError(f"500 directory must contain 9 PNGs, got {len(files)}")
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for name, background in (("浅色", (248, 248, 248, 255)), ("深色", (22, 22, 26, 255))):
        canvas = Image.new("RGBA", master.size, background)
        canvas.alpha_composite(master)
        canvas.convert("RGB").save(args.out_dir / f"九宫格母图-{name}.jpg", "JPEG", quality=95, optimize=True)

        cell, gap = 360, 28
        contact = Image.new("RGBA", (cell * 3 + gap * 4, cell * 3 + gap * 4), background)
        for index, path in enumerate(files):
            sticker = Image.open(path).convert("RGBA")
            sticker.thumbnail((cell, cell), Image.Resampling.LANCZOS)
            row, col = divmod(index, 3)
            x = gap + col * (cell + gap) + (cell - sticker.width) // 2
            y = gap + row * (cell + gap) + (cell - sticker.height) // 2
            contact.alpha_composite(sticker, (x, y))
        contact.convert("RGB").save(args.out_dir / f"九宫格拆分检查-{name}.jpg", "JPEG", quality=95, optimize=True)
        print(f"wrote {name} previews")


if __name__ == "__main__":
    main()
