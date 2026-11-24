#!/usr/bin/env python3
"""按 drama-bgm 第 5 节强度规则、提示词词数和视角字段逐集自查 plan.json，只用标准库。

用法: python3 scripts/check.py plan.json
  1. 相邻两条至少差 2 档
  2. 主峰前一条至少低 4 档
  3. 每集必须有且只有一个主峰（level 6）
  4. bed 条 duration 合计不超过全集一半；bed 条 level 只能 0–2
  另查: 每条 prompt 不超过 70 个英文词；BPM 在戏剧作用区间内；相邻换调远近和判定表一致（3、5 远，4 近，不同调）；pov 写了类型；每条有 pov 和 pov_evidence；palette 有 Preferred；basis 有偏好推导；SA3 不写 negative，ElevenLabs 的 negative 只有 lyrics
有违规时逐条打印并以退出码 1 结束。
"""
import json
import re
import pathlib
import sys

TOP, ADJ_MIN, PRE_PEAK_MIN, BED_MAX, MAX_WORDS = 6, 2, 4, 2, 70
ROLE_BPM = {"紧张": (70, 100), "讽刺": (85, 110), "揭示": (70, 100), "推进": (85, 120), "决心": (85, 120),
            "释放": (120, 150), "亲密": (60, 80), "悲恸": (60, 80), "回忆": (60, 80)}
POV_TYPES = ("主角", "配角", "反派", "被针对", "双人", "过去的自己")
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEY_RE = re.compile(r"\b([A-G])([#b]?) (major|minor)\b")


def text(c):
    return c.get("prompt") or " ".join(c.get("styles", []))


def key_of(c):
    m = KEY_RE.search(text(c))
    return ((NOTE[m[1]] + {"#": 1, "b": -1}.get(m[2], 0)) % 12, m[3]) if m else None


def relation(a, b):
    """near = 关系大小调或上下五度；far = 三度关系或同主音大小调互换。"""
    d = (b[0] - a[0]) % 12
    if a[1] == b[1]:
        return {0: "same", 5: "near", 7: "near", 3: "far", 4: "far", 8: "far", 9: "far"}.get(d, "other")
    if d == 0:
        return "far"
    return "near" if (a[1], d) in (("minor", 3), ("major", 9)) else "other"



def check(plan):
    cues = plan.get("cues") or []
    if not cues:
        return ["plan 里没有 cues"]
    errs = []
    for c in cues:
        miss = [k for k in ("name", "duration", "level", "pov", "pov_evidence") if not c.get(k) and c.get(k) != 0]
        if miss:
            errs.append(f'{c.get("name", "?")} 缺字段 {miss}')
    if errs:
        return errs
    neg = plan.get("negative")
    if any("styles" in c for c in cues):
        if neg not in ("lyrics", ["lyrics"]):
            errs.append(f"ElevenLabs 的 negative 应只有 lyrics，现在是 {neg!r}")
    elif neg is not None:
        errs.append(f"SA3 不写 negative，现在是 {neg!r}")
    if "Preferred:" not in plan.get("palette", ""):
        errs.append("palette 缺 Preferred: 一句")
    errs += [f'{c["name"]} basis 缺偏好推导（偏好：视角 × 情绪 × level → 曲风）' for c in cues if "偏好：" not in c.get("basis", "")]
    errs += [f'{c["name"]} 不应单独写 negative' for c in cues if "negative" in c]
    for i, c in enumerate(cues):
        if not any(t in c["pov"] for t in POV_TYPES):
            errs.append(f'{c["name"]} pov 没写类型（{" / ".join(POV_TYPES)}）')
        m = re.match(r"\s*(\d)\s*([^\s；;，,。]+)", c.get("basis", ""))
        bpm = re.search(r"(\d+) ?BPM", text(c))
        if not m or m[2] not in ROLE_BPM:
            errs.append(f'{c["name"]} basis 开头应是「判定表编号 戏剧作用」，戏剧作用取 {"、".join(ROLE_BPM)}')
            continue
        lo, hi = ROLE_BPM[m[2]]
        if bpm and not lo <= int(bpm[1]) <= hi:
            errs.append(f'{c["name"]} {bpm[1]} BPM 不在{m[2]}的 {lo}–{hi} 内')
        if i == 0:
            continue
        a, b = key_of(cues[i - 1]), key_of(c)
        if not (a and b):
            continue
        rel, want = relation(a, b), {"3": "far", "5": "far", "4": "near"}.get(m[1])
        if rel == "same":
            errs.append(f'{cues[i - 1]["name"]}→{c["name"]} 没换调')
        elif want and rel != want:
            errs.append(f'{cues[i - 1]["name"]}→{c["name"]} 判定表第 {m[1]} 条应换{"远" if want == "far" else "近"}关系调，现在不是')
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
    print(f"{plan.get('episode', '')} 全集 {total}s，bed 占比 {bed / total:.0%}，主峰 {[cues[i]['name'] for i in peaks]}")
    return errs


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    except (OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"读不了 plan.json：{e}")
    episodes = plan.get("episodes") or [plan]
    errs = [f'{ep.get("episode", "?")} {e}' for ep in episodes for e in check(ep)]
    for e in errs:
        print("✗", e)
    print("通过" if not errs else f"{len(errs)} 项不通过")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
