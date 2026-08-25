#!/usr/bin/env python3
"""Validate a 9-source, 240, 500, and transparent 3x3 master delivery."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def parse_color(raw: str) -> tuple[int, int, int]:
    value = raw.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError("颜色必须是 6 位十六进制")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def pngs(directory: Path) -> list[Path]:
    return sorted(directory.glob("*.png"))


def assert_corners_transparent(alpha: np.ndarray, path: Path) -> None:
    corners = [int(alpha[0, 0]), int(alpha[0, -1]), int(alpha[-1, 0]), int(alpha[-1, -1])]
    if corners != [0, 0, 0, 0]:
        raise AssertionError(f"{path}: corners are not transparent: {corners}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--dir-240", type=Path, required=True)
    parser.add_argument("--dir-500", type=Path, required=True)
    parser.add_argument("--master", type=Path)
    parser.add_argument("--key-color", default="#ff00ff")
    parser.add_argument("--safe-margin", type=int, default=24)
    args = parser.parse_args()
    key = parse_color(args.key_color)

    sources = pngs(args.source_dir)
    if len(sources) != 9:
        raise AssertionError(f"source count={len(sources)}, expected 9")
    source_sizes = set()
    for path in sources:
        image = Image.open(path).convert("RGB")
        source_sizes.add(image.size)
        pixels = np.asarray(image)
        corners = [tuple(pixels[y, x]) for x, y in [(0, 0), (image.width - 1, 0), (0, image.height - 1), (image.width - 1, image.height - 1)]]
        if not all(corner == key for corner in corners):
            raise AssertionError(f"{path}: keyed corners are not {key}: {corners}")
    if len(source_sizes) != 1:
        raise AssertionError(f"source sizes differ: {sorted(source_sizes)}")
    print(f"chroma-sources: PASS | count=9 | size={next(iter(source_sizes))} | RGB key={key}")

    for directory, expected in ((args.dir_240, (240, 240)), (args.dir_500, (500, 500))):
        files = pngs(directory)
        if len(files) != 9:
            raise AssertionError(f"{directory}: count={len(files)}, expected 9")
        for path in files:
            image = Image.open(path)
            if image.mode != "RGBA" or image.size != expected:
                raise AssertionError(f"{path}: expected RGBA {expected}, got {image.mode} {image.size}")
            rgba = np.asarray(image)
            alpha = rgba[:, :, 3]
            if int(alpha.max()) == 0:
                raise AssertionError(f"{path}: empty subject")
            assert_corners_transparent(alpha, path)
            residue = ((rgba[:, :, 0] == key[0]) & (rgba[:, :, 1] == key[1]) & (rgba[:, :, 2] == key[2]) & (alpha > 0)).sum()
            if int(residue):
                raise AssertionError(f"{path}: visible exact key residue={int(residue)}")
        print(f"{directory}: PASS | count=9 | size={expected} | RGBA | transparent corners | key residue=0")

    if args.master:
        image = Image.open(args.master)
        if image.mode != "RGBA" or image.width != image.height or image.width % 3:
            raise AssertionError(f"{args.master}: expected square RGBA divisible by 3, got {image.mode} {image.size}")
        alpha = np.asarray(image.getchannel("A"))
        assert_corners_transparent(alpha, args.master)
        cell = image.width // 3
        if args.safe_margin * 2 >= cell:
            raise AssertionError("safe-margin is too large for the master cell")
        for boundary in (cell, cell * 2):
            if int(alpha[:, boundary - args.safe_margin : boundary + args.safe_margin].max()):
                raise AssertionError(f"{args.master}: vertical boundary strip is not transparent at {boundary}")
            if int(alpha[boundary - args.safe_margin : boundary + args.safe_margin, :].max()):
                raise AssertionError(f"{args.master}: horizontal boundary strip is not transparent at {boundary}")
        print(f"master: PASS | size={image.size} | RGBA | corners transparent | boundary strips={args.safe_margin}px transparent")


if __name__ == "__main__":
    main()
