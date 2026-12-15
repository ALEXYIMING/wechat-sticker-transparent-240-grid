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
    parser.add_argument("--matte-source", choices=["native", "green", "magenta", "legacy"],
                        default="legacy", help="Actual screen of the master, independent of archive copies")
    args = parser.parse_args()
    key = parse_color(args.key_color)
    screen = {"native": None, "green": (0, 255, 0), "magenta": (255, 0, 255), "legacy": key}[args.matte_source]

    sources = pngs(args.source_dir)
    if len(sources) != 9:
        raise AssertionError(f"source count={len(sources)}, expected 9")
    if [p.name[:3] for p in sources] != [f"{n:02d}-" for n in range(1, 10)]:
        raise AssertionError("expected unique ordered source IDs 01- through 09-")
    source_sizes = set()
    for path in sources:
        image = Image.open(path)
        if image.format != "PNG" or image.mode != "RGB" or image.width != image.height:
            raise AssertionError(f"{path}: expected square RGB PNG")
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
        for source, path in zip(sources, files):
            if path.stem not in (source.stem, f"{source.stem}-{expected[0]}"):
                raise AssertionError(f"{path}: filename does not match {source.name}")
            image = Image.open(path)
            if image.format != "PNG" or image.n_frames != 1:
                raise AssertionError(f"{path}: expected static PNG")
            if image.mode != "RGBA" or image.size != expected:
                raise AssertionError(f"{path}: expected RGBA {expected}, got {image.mode} {image.size}")
            rgba = np.asarray(image)
            alpha = rgba[:, :, 3]
            if int(alpha.max()) == 0:
                raise AssertionError(f"{path}: empty subject")
            assert_corners_transparent(alpha, path)
            if screen is not None:
                distance = np.abs(rgba[:, :, :3].astype(np.int16) - screen).max(axis=2)
                if np.any((distance == 0) & (alpha > 0)):
                    raise AssertionError(f"{path}: visible exact key residue")
                count = int(((distance <= 42) & (alpha >= 64)).sum())
                if count:
                    print(f"WARNING {path}: review {count} pixels close to screen color")
        print(f"{directory}: PASS | count=9 | size={expected} | RGBA | transparent corners | matte={args.matte_source}")

    if args.master:
        image = Image.open(args.master)
        if image.mode != "RGBA" or image.width != image.height or image.width % 3:
            raise AssertionError(f"{args.master}: expected square RGBA divisible by 3, got {image.mode} {image.size}")
        alpha = np.asarray(image.getchannel("A"))
        assert_corners_transparent(alpha, args.master)
        cell = image.width // 3
        if source_sizes != {(cell, cell)}:
            raise AssertionError("master and source cell dimensions differ")
        if args.safe_margin < 0 or args.safe_margin * 2 >= cell:
            raise AssertionError("safe-margin is too large for the master cell")
        for i in range(9):
            row, col = divmod(i, 3)
            if not alpha[row*cell:(row+1)*cell, col*cell:(col+1)*cell].max():
                raise AssertionError(f"master cell {i+1} is empty")
        for boundary in (cell, cell * 2) if args.safe_margin else ():
            if int(alpha[:, boundary - args.safe_margin : boundary + args.safe_margin].max()):
                raise AssertionError(f"{args.master}: vertical boundary strip is not transparent at {boundary}")
            if int(alpha[boundary - args.safe_margin : boundary + args.safe_margin, :].max()):
                raise AssertionError(f"{args.master}: horizontal boundary strip is not transparent at {boundary}")
        print(f"master: PASS | size={image.size} | RGBA | corners transparent | boundary strips={args.safe_margin}px transparent")


if __name__ == "__main__":
    main()
