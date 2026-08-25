#!/usr/bin/env python3
"""Remove only exact low-alpha chroma-key residue from final PNGs."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def parse_color(raw: str) -> tuple[int, int, int]:
    value = raw.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError("颜色必须是 6 位十六进制，例如 #ff00ff")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def iter_pngs(paths: list[Path]):
    for path in paths:
        if path.is_dir():
            yield from sorted(path.glob("*.png"))
        elif path.suffix.lower() == ".png":
            yield path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--key-color", default="#ff00ff")
    parser.add_argument("--alpha-max", type=int, default=2)
    args = parser.parse_args()
    key = parse_color(args.key_color)
    if args.alpha_max < 0 or args.alpha_max > 255:
        raise ValueError("alpha-max 必须在 0 到 255 之间")

    for path in iter_pngs(args.paths):
        with Image.open(path) as image:
            rgba = image.convert("RGBA")
        data = np.asarray(rgba).copy()
        residue = (
            (data[:, :, 0] == key[0])
            & (data[:, :, 1] == key[1])
            & (data[:, :, 2] == key[2])
            & (data[:, :, 3] <= args.alpha_max)
            & (data[:, :, 3] > 0)
        )
        count = int(residue.sum())
        if count:
            data[residue] = (0, 0, 0, 0)
            Image.fromarray(data).save(path, "PNG", optimize=True)
        print(f"{path}: removed_exact_low_alpha={count}")


if __name__ == "__main__":
    main()
