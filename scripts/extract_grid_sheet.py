#!/usr/bin/env python3
"""Recover alpha from a green screen/checkerboard, then split a safe 3x3 sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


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


def green_candidate_mask(rgb: np.ndarray) -> np.ndarray:
    red = rgb[:, :, 0]
    green = rgb[:, :, 1]
    blue = rgb[:, :, 2]
    return (
        (green >= 100)
        & (green >= red + 40)
        & (green >= blue + 40)
    )


def recover_edge_green(image: Image.Image, remove_enclosed: bool = False) -> Image.Image:
    """Remove green screen pixels, preferring edge-connected regions."""

    rgba = image.convert("RGBA")
    rgb = np.asarray(rgba.convert("RGB"), dtype=np.int16)
    candidate = green_candidate_mask(rgb).astype(np.uint8)
    candidate = cv2.morphologyEx(
        candidate,
        cv2.MORPH_CLOSE,
        np.ones((3, 3), np.uint8),
        iterations=1,
    )
    _, labels, _, _ = cv2.connectedComponentsWithStats(candidate, 8)
    border_labels = np.unique(
        np.concatenate(
            [labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]]
        )
    )
    border_labels = border_labels[border_labels != 0]
    if not len(border_labels):
        raise ValueError("未检测到与画布边缘连通的绿幕区域")

    background = np.isin(labels, border_labels)
    near_green = (
        (rgb[:, :, 1] >= 80)
        & (rgb[:, :, 1] >= rgb[:, :, 0] + 20)
        & (rgb[:, :, 1] >= rgb[:, :, 2] + 20)
    )
    expanded = cv2.dilate(background.astype(np.uint8), np.ones((3, 3), np.uint8), 1)
    background |= expanded.astype(bool) & near_green
    if remove_enclosed:
        background |= green_candidate_mask(rgb)

    data = np.asarray(rgba).copy()
    data[background] = (0, 0, 0, 0)
    if remove_enclosed:
        alpha = data[:, :, 3]
        red = data[:, :, 0].astype(np.int16)
        green = data[:, :, 1].astype(np.int16)
        blue = data[:, :, 2].astype(np.int16)
        spill = (
            (alpha > 0)
            & (green >= red + 10)
            & (green >= blue + 10)
        )
        data[:, :, 1][spill] = np.maximum(data[:, :, 0][spill], data[:, :, 2][spill])
    return Image.fromarray(data)


def has_green_border(image: Image.Image) -> bool:
    rgba = image.convert("RGBA")
    rgb = np.asarray(rgba.convert("RGB"), dtype=np.int16)
    border = np.concatenate(
        [rgb[0, :], rgb[-1, :], rgb[:, 0], rgb[:, -1]], axis=0
    )
    return bool(green_candidate_mask(border.reshape((-1, 1, 3))).mean() >= 0.45)


def recover_background(
    image: Image.Image, mode: str, remove_enclosed_green: bool
) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = np.asarray(rgba.getchannel("A"))
    if alpha.min() < 255 or mode == "none":
        return rgba
    if mode == "green" or (mode == "auto" and has_green_border(rgba)):
        return recover_edge_green(rgba, remove_enclosed=remove_enclosed_green and mode == "green")
    if mode in {"auto", "checkerboard"}:
        return recover_checkerboard(rgba)
    raise ValueError(f"未知输入背景模式: {mode}")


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
) -> None:
    width, height = sheet.size
    if width != height or width % 3:
        raise ValueError(f"母图必须是可被 3 整除的正方形，实际为 {width}x{height}")
    cell = width // 3
    if safe_margin < 0 or safe_margin * 2 >= cell:
        raise ValueError("safe-margin 必须大于等于 0 且小于单格的一半")
    if labels and len(labels) != 9:
        raise ValueError("labels 必须恰好提供 9 个表情后缀")

    labels = labels or [None] * 9
    transparent_sheet.parent.mkdir(parents=True, exist_ok=True)
    transparent_crops.mkdir(parents=True, exist_ok=True)
    keyed_crops.mkdir(parents=True, exist_ok=True)

    usable = cell - safe_margin * 2
    packed = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    for index, label in enumerate(labels, 1):
        row, col = divmod(index - 1, 3)
        crop = sheet.crop((col * cell, row * cell, (col + 1) * cell, (row + 1) * cell))
        crop = crop.resize((usable, usable), Image.Resampling.LANCZOS)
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
        choices=("auto", "green", "checkerboard", "none"),
        default="auto",
        help="输入母图背景；默认自动识别边缘绿幕或棋盘格",
    )
    parser.add_argument(
        "--remove-enclosed-green",
        action="store_true",
        help="绿幕模式下同时移除封闭的绿幕像素；仅在提示词禁止主体使用绿色时启用",
    )
    args = parser.parse_args()

    with Image.open(args.sheet) as source:
        sheet = recover_background(
            source, args.input_background, args.remove_enclosed_green
        )
    split_sheet(
        sheet,
        args.transparent_sheet,
        args.transparent_crops,
        args.keyed_crops,
        args.base_name,
        args.labels,
        parse_color(args.key_color),
        args.safe_margin,
    )


if __name__ == "__main__":
    main()
