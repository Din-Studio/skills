#!/usr/bin/env python3
"""按 drama-bgm 第 5 节强度规则和提示词词数自查 plan.json，只用标准库。

用法: python3 scripts/check.py plan.json
  1. 相邻两条至少差 2 档
  2. 主峰前一条至少低 4 档
  3. 每集必须有且只有一个主峰（level 6）
  4. bed 条 duration 合计不超过全集一半；bed 条 level 只能 0–2
  另查: 每条 prompt 不超过 70 个英文词
有违规时逐条打印并以退出码 1 结束。
"""
import json
import pathlib
import sys

TOP, ADJ_MIN, PRE_PEAK_MIN, BED_MAX, MAX_WORDS = 6, 2, 4, 2, 70


def check(plan):
    cues = plan.get("cues") or []
    if not cues:
        return ["plan 里没有 cues"]
    errs = []
    for c in cues:
        miss = [k for k in ("name", "duration", "level") if k not in c]
        if miss:
            errs.append(f'{c.get("name", "?")} 缺字段 {miss}')
    if errs:
        return errs
    lv = [c["level"] for c in cues]
    for a, b in zip(cues, cues[1:]):
        if abs(a["level"] - b["level"]) < ADJ_MIN:
            errs.append(f'规则1 {a["name"]}→{b["name"]} 只差 {abs(a["level"] - b["level"])} 档')
    peaks = [i for i, x in enumerate(lv) if x == TOP]
    if len(peaks) != 1:
        errs.append(f"规则3 主峰（level {TOP}）有 {len(peaks)} 个，必须正好 1 个")
    for i in peaks:
        if i == 0:
            errs.append(f'规则2 {cues[i]["name"]} 是第一条，前面没有压低的一条')
        elif TOP - lv[i - 1] < PRE_PEAK_MIN:
            errs.append(f'规则2 {cues[i - 1]["name"]} 只比主峰低 {TOP - lv[i - 1]} 档')
    total = sum(c["duration"] for c in cues)
    bed = sum(c["duration"] for c in cues if c.get("bed"))
    if bed > total / 2:
        errs.append(f"规则4 bed 合计 {bed}s，超过全集 {total}s 的一半")
    for c in cues:
        if c.get("bed") and c["level"] > BED_MAX:
            errs.append(f'{c["name"]} 是 bed，level {c["level"]} 超过 {BED_MAX}')
        words = len(c.get("prompt", "").split())
        if words > MAX_WORDS:
            errs.append(f'{c["name"]} 提示词 {words} 词，超过 {MAX_WORDS}')
    print(f"全集 {total}s，bed 占比 {bed / total:.0%}，主峰 {[cues[i]['name'] for i in peaks]}")
    return errs


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    except (OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"读不了 plan.json：{e}")
    errs = check(plan)
    for e in errs:
        print("✗", e)
    print("通过" if not errs else f"{len(errs)} 项不通过")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
