#!/usr/bin/env python3
"""按响度规则自查 plan.json，给了纯 BGM 轨时再实测每条响度。

用法: python3 -I check.py plan.json [<out>.bgm.wav]
规则（1 档 = 2 LU，level 0..6，6 = 主峰）:
  1. 相邻两条至少差 2 档（4 LU）
  2. 主峰前一条至少低 4 档（8 LU）
  3. 一集只有一个主峰（每 90 秒最多一个，至少一个）
  4. 铺垫条（bed: true，没鼓慢铺）总时长不超过有音乐总时长的一半
另查留白：条目不能重叠；前一条 end 早于后一条 start 的空档最多一处，长 2–5 秒。
有违规时退出码 1。
"""
import json
import math
import pathlib
import re
import subprocess
import sys

STEP_LU, TOP = 2.0, 6
ADJ_MIN, PRE_PEAK_MIN = 2, 4
GAP_MIN, GAP_MAX, GAP_EPS = 2.0, 5.0, 0.05


def measure(wav, start, end):
    """测 [start+1, end-1.5) 的积分响度，避开淡入淡出。"""
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", wav, "-af", f"atrim={start + 1}:{end - 1.5},ebur128",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    cues = json.loads(pathlib.Path(sys.argv[1]).read_text())["cues"]
    errs = []
    lv = [c["level"] for c in cues]
    for a, b in zip(cues, cues[1:]):
        if abs(a["level"] - b["level"]) < ADJ_MIN:
            errs.append(f'规则1 {a["name"]}→{b["name"]} 只差 {abs(a["level"] - b["level"])} 档')
    gaps = []
    for a, b in zip(cues, cues[1:]):
        g = b["start"] - a["end"]
        if g < -GAP_EPS:
            errs.append(f'{a["name"]} 与 {b["name"]} 重叠 {-g:.2f}s')
        elif g > GAP_EPS:
            gaps.append(g)
            if not GAP_MIN <= g <= GAP_MAX:
                errs.append(f'留白 {a["name"]}→{b["name"]} 长 {g:.1f}s，应为 {GAP_MIN:.0f}–{GAP_MAX:.0f} 秒')
    if len(gaps) > 1:
        errs.append(f"留白 {len(gaps)} 处，一集最多一处")
    peaks = [i for i, x in enumerate(lv) if x == TOP]
    total = cues[-1]["end"] - cues[0]["start"]
    music = sum(c["end"] - c["start"] for c in cues)
    allowed = max(1, math.floor(total / 90))
    if not 1 <= len(peaks) <= allowed:
        errs.append(f"规则3 主峰(level {TOP}) {len(peaks)} 个，{total:.0f} 秒允许 1–{allowed} 个")
    for i in peaks:
        if i == 0:
            errs.append(f'规则2 {cues[i]["name"]} 是第一条，前面没有憋的段落')
        elif TOP - lv[i - 1] < PRE_PEAK_MIN:
            errs.append(f'规则2 {cues[i - 1]["name"]} 只比主峰低 {TOP - lv[i - 1]} 档')
    bed = sum(c["end"] - c["start"] for c in cues if c.get("bed"))
    if bed > music / 2:
        errs.append(f"规则4 铺垫 {bed:.1f}s 超过有音乐时长 {music:.1f}s 的一半")

    print(f"铺垫占比 {bed / music:.0%}，留白 {[round(g, 1) for g in gaps]}，主峰 {[cues[i]['name'] for i in peaks]}")
    if len(sys.argv) == 3:
        meas = [measure(sys.argv[2], c["start"], c["end"]) for c in cues]
        for c, m in zip(cues, meas):
            print(f'{c["name"]:<14} level {c["level"]}  实测 {m:6.1f} LUFS')
        for (a, ma), (b, mb) in zip(zip(cues, meas), list(zip(cues, meas))[1:]):
            if abs(ma - mb) < ADJ_MIN * STEP_LU - 1:  # 留 1 LU 测量容差
                errs.append(f'实测 {a["name"]}→{b["name"]} 只差 {abs(ma - mb):.1f} LU，听着像一条平线')
        for i in peaks:
            if i and meas[i] - meas[i - 1] < PRE_PEAK_MIN * STEP_LU - 1:
                errs.append(f'实测 主峰前只低 {meas[i] - meas[i - 1]:.1f} LU')
    for e in errs:
        print("✗", e)
    print("通过" if not errs else f"{len(errs)} 项不通过")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
