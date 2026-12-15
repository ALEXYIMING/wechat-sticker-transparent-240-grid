#!/usr/bin/env python3
"""Choose nine reproducible reactions from the bilingual table. No model calls."""
import argparse
import json
from pathlib import Path
import random
import secrets


def choose(seed, fixed):
    path = Path(__file__).resolve().parents[1] / "references/grid-prompt.md"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith("| 分类"):
            group, name, cue = (cell.strip() for cell in line.strip("|").split("|"))
            rows.append(dict(group=group, name=name, cue=cue))
    if len(rows) != 24 or len({row["name"] for row in rows}) != 24:
        raise ValueError("Check the bilingual reaction table")
    if len(fixed) > 9 or len(set(fixed)) != len(fixed):
        raise ValueError("Expected at most nine distinct choices")
    rng = random.Random(seed)
    by_name = {row["name"]: row for row in rows}
    chosen = [by_name.get(name, dict(group="指定", name=name, cue=None)) for name in fixed]
    groups = list(dict.fromkeys(row["group"] for row in rows))
    rng.shuffle(groups)
    extra = []
    for group in groups:
        if len(chosen) + len(extra) < 9 and not any(row["group"] == group for row in chosen):
            extra.append(rng.choice([row for row in rows if row["group"] == group]))
    rest = [row for row in rows if row not in chosen and row not in extra]
    extra.extend(rng.sample(rest, 9 - len(chosen) - len(extra)))
    rng.shuffle(extra)
    return chosen + extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--fixed", nargs="+", default=[])
    args = parser.parse_args()
    seed = secrets.randbits(32) if args.seed is None else args.seed
    print(json.dumps(dict(seed=seed, cells=choose(seed, args.fixed)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
