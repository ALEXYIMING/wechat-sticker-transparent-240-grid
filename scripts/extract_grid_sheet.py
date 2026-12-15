#!/usr/bin/env python3
"""Recover alpha from a green screen/checkerboard, then split a safe 3x3 sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from sticker_matte import check_alpha, load_static, remove_key


def parse_color(raw: str) -> tuple[int, int, int]:
    value = raw.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError("颜色必须是 6 位十六进制，例如 #ff00ff")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def recover_checkerboard(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = np.asarray(rgba.getchannel("A"))
    if alpha.min() < 255:
        return rgba

    rgb = np.asarray(rgba.convert("RGB"), dtype=np.int16)
    saturation = rgb.max(axis=2) - rgb.min(axis=2)
    luminance = rgb.mean(axis=2)
    candidate = ((saturation <= 38) & (luminance >= 160)).astype(np.uint8)
    _, labels, _, _ = cv2.connectedComponentsWithStats(candidate, 8)
    border_labels = np.unique(
        np.concatenate(
            [labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]]
        )
    )
    border_labels = border_labels[border_labels != 0]
    background = np.isin(labels, border_labels)

    kernel = np.ones((3, 3), np.uint8)
    expanded = cv2.dilate(background.astype(np.uint8), kernel, iterations=1).astype(bool)
    neutral_edge = (saturation <= 60) & (luminance >= 125)
    background |= expanded & neutral_edge

    data = np.asarray(rgba).copy()
    data[background] = (0, 0, 0, 0)
    return Image.fromarray(data)


def recover_background(image, mode, remove_enclosed_green):
    rgba = image.convert("RGBA")
    if rgba.getchannel("A").getextrema()[0] < 255:
        return remove_key(rgba)
    if mode == "none":
        return check_alpha(rgba)
    if mode == "checkerboard":
        return check_alpha(recover_checkerboard(rgba))
    if remove_enclosed_green and mode != "green":
        raise ValueError("清理封闭绿幕需要显式指定 green")
    return remove_key(rgba, expected=mode, enclosed=remove_enclosed_green)


def check_layout(sheet):
    """Check the unsplit sheet, before adding any artificial clear margins."""
    alpha = np.asarray(sheet.getchannel("A"))
    cell = sheet.width // 3
    for position in (cell, 2 * cell):
        if (alpha[:, position-1:position+1].max() >= 16 or
                alpha[position-1:position+1, :].max() >= 16):
            raise ValueError(f"原图在 {position}px 分界处有可见内容，请核对跨格或偏移，尚未切图")
    for i in range(9):
        row, col = divmod(i, 3)
        if alpha[row*cell:(row+1)*cell, col*cell:(col+1)*cell].max() < 16:
            raise ValueError(f"第 {i+1} 格为空或几乎不可见")


def output_stem(base_name: str, index: int, label: str | None) -> str:
    if label:
        return f"{index:02d}-{base_name}-{label}"
    return f"{index:02d}-{base_name}"


def split_sheet(
    sheet: Image.Image,
    transparent_sheet: Path,
    transparent_crops: Path,
    keyed_crops: Path,
    base_name: str,
    labels: list[str],
    key_color: tuple[int, int, int],
    safe_margin: int,
    pixel_art: bool = False,
) -> None:
    width, height = sheet.size
    if width != height or width % 3:
        raise ValueError(f"母图必须是可被 3 整除的正方形，实际为 {width}x{height}")
    cell = width // 3
    if safe_margin < 0 or safe_margin * 2 >= cell:
        raise ValueError("safe-margin 必须大于等于 0 且小于单格的一半")
    if labels and len(labels) != 9:
        raise ValueError("labels 必须恰好提供 9 个表情后缀")

    check_layout(sheet)
    labels = labels or [None] * 9
    if any(not value.strip() or "/" in value or "\\" in value for value in [base_name, *filter(None, labels)]):
        raise ValueError("主题和标签应为文件名，不可含路径分隔符")
    if transparent_crops.resolve() == keyed_crops.resolve():
        raise ValueError("透明单格与键控副本需要分目录")
    names = [output_stem(base_name, i, label) + ".png" for i, label in enumerate(labels, 1)]
    paths = [transparent_sheet, *(root / name for root in (transparent_crops, keyed_crops) for name in names)]
    if len({path.resolve() for path in paths}) != len(paths) or any(path.exists() or path.is_symlink() for path in paths):
        raise ValueError("输出路径重复或文件已存在，请使用新目录")
    transparent_sheet.parent.mkdir(parents=True, exist_ok=True)
    transparent_crops.mkdir(parents=True, exist_ok=True)
    keyed_crops.mkdir(parents=True, exist_ok=True)

    usable = cell - safe_margin * 2
    packed = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    for index, label in enumerate(labels, 1):
        row, col = divmod(index - 1, 3)
        crop = sheet.crop((col * cell, row * cell, (col + 1) * cell, (row + 1) * cell))
        resample = Image.Resampling.NEAREST if pixel_art else Image.Resampling.LANCZOS
        crop = crop.resize((usable, usable), resample)
        packed.alpha_composite(crop, (col * cell + safe_margin, row * cell + safe_margin))

        safe_crop = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        safe_crop.alpha_composite(crop, (safe_margin, safe_margin))
        stem = output_stem(base_name, index, label)
        safe_crop.save(transparent_crops / f"{stem}.png", "PNG", optimize=True)

        keyed = Image.new("RGBA", (cell, cell), (*key_color, 255))
        keyed.alpha_composite(safe_crop)
        keyed.convert("RGB").save(keyed_crops / f"{stem}.png", "PNG", optimize=True)

    packed.save(transparent_sheet, "PNG", optimize=True)
    print(f"母图: {transparent_sheet} | {packed.size} | safe_margin={safe_margin}")
    print(f"拆分源图: {transparent_crops} | 9 张 RGBA")
    print(f"键控源图: {keyed_crops} | 9 张 RGB {key_color}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--transparent-sheet", type=Path, required=True)
    parser.add_argument("--transparent-crops", type=Path, required=True)
    parser.add_argument("--keyed-crops", type=Path, required=True)
    parser.add_argument("--base-name", default="主题")
    parser.add_argument("--labels", nargs=9, default=[])
    parser.add_argument("--key-color", default="#ff00ff")
    parser.add_argument("--safe-margin", type=int, default=24)
    parser.add_argument(
        "--input-background",
        choices=("auto", "green", "magenta", "checkerboard", "none"),
        default="auto",
        help="输入母图背景；默认仅识别真实透明、绿幕或洋红幕，烘焙棋盘格需显式指定",
    )
    parser.add_argument(
        "--remove-enclosed-green",
        action="store_true",
        help="绿幕模式下同时移除封闭的绿幕像素；仅在提示词禁止主体使用绿色时启用",
    )
    parser.add_argument("--normalize-grid", action="store_true",
                        help="Pad a verified square master by at most two transparent pixels")
    parser.add_argument("--pixel-art", action="store_true")
    args = parser.parse_args()

    sheet = recover_background(load_static(args.sheet), args.input_background, args.remove_enclosed_green)
    if args.normalize_grid and sheet.width == sheet.height and sheet.width % 3:
        pad = (-sheet.width) % 3
        normalized = Image.new("RGBA", (sheet.width + pad, sheet.height + pad))
        normalized.alpha_composite(sheet, (pad // 2, pad // 2))
        sheet = normalized
    split_sheet(
        sheet,
        args.transparent_sheet,
        args.transparent_crops,
        args.keyed_crops,
        args.base_name,
        args.labels,
        parse_color(args.key_color),
        args.safe_margin,
        args.pixel_art,
    )


if __name__ == "__main__":
    main()
