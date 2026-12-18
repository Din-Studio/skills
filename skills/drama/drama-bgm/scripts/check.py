#!/usr/bin/env python3
"""按 drama-bgm 第 5 节主峰和 bed 规则、提示词词数、视角字段和参考作品字段逐集自查 plan.json，只用标准库。

用法: python3 scripts/check.py plan.json
  1. 每集必须有且只有一个主峰（level 6）
  2. bed 条 level 只能 0–2
  另查: 每条 prompt 不超过 70 个英文词；ElevenLabs 的 text 在 110–260 个英文词之间（目标 110–200，略超不报错）；BPM 在戏剧作用区间内，或 basis 写了「速度跟所借的戏」；相邻两条不同调；pov 写了类型；每条有 pov、pov_source、pov_evidence，pov_source 以「第 N 档」开头且档和类型对得上；genre_works 有 1–3 部、三项齐全、style 是英文、作品名不进 palette 和提示词；references 至少 1 条、五项齐全、borrow 是英文且至少 4 个短语、每条音乐都被某一条的 for 覆盖、作品名不进 palette 和提示词；palette 有 Preferred；basis 有偏好推导；SA3 不写 negative，ElevenLabs 的 negative 只有 lyrics
  Suno 计划（顶层 model=suno）另查: 有 episodes、不写 negative；duration 为 1–45 整数，短于 10 秒只允许集尾且 hook=true；generation_duration 写了就等于 max(16, duration)；参考素材 audios/videos/images/midis 只写一类、条数和后缀合规，写了参考就不写 generation_duration；style 为 1–1000 字符，条目不写 prompt/styles/text/negative；from/to 非空，level 为 0–6 整数；不查 BPM 和换调。非 Suno 计划出现 style、generation_duration 或参考素材报错
有违规时逐条打印并以退出码 1 结束。
"""
import json
import re
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I / -P 下脚本目录不在导入路径里
from suno import MODEL, request_for

TOP, BED_MAX, MAX_WORDS = 6, 2, 70
TEXT_WORDS = (110, 260)  # reference/model-elevenlabs.md 的目标是 110–200 词；留出余量，略超不让模型回头删
ROLE_BPM = {"紧张": (70, 100), "讽刺": (85, 110), "揭示": (70, 100), "推进": (85, 120), "决心": (85, 120),
            "释放": (80, 150), "亲密": (60, 80), "悲恸": (60, 80), "回忆": (60, 80)}
POV_TYPES = ("主角", "配角", "反派", "被针对", "双人", "过去的自己")
# 第 3 节：停在第几档，pov 就该是哪几种类型
TIER_TYPES = {"1": ("主角", "双人", "过去的自己"), "2": ("配角",), "3": ("被针对",), "4": ("反派",)}
TIER_RE = re.compile(r"\s*第\s*([1-4])\s*档")
BORROW_MIN = 4
REF_FIELDS = ("work", "scene", "music", "borrow", "for")
GENRE_FIELDS, GENRE_WORKS_MAX = ("work", "why", "style"), 3
CUE_ID_RE = re.compile(r"M\d+[a-z]?")
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEY_RE = re.compile(r"\b([A-G])([#b]?) (major|minor)\b")


def text(c):
    return c.get("prompt") or str(c.get("style") or "") or " ".join(c.get("styles", []))


def key_of(c):
    m = KEY_RE.search(text(c))
    return ((NOTE[m[1]] + {"#": 1, "b": -1}.get(m[2], 0)) % 12, m[3]) if m else None


def title_of(work):
    return re.split(r"[（(]", work)[0].strip().lower()


def genre_errors(plan, episodes):
    """第 1 节：全剧一份 genre_works，定本剧曲风的同题材作品。"""
    works = plan.get("genre_works") or []
    if not 1 <= len(works) <= GENRE_WORKS_MAX:
        return [f"genre_works 应有 1–{GENRE_WORKS_MAX} 部定曲风的同题材作品，现在是 {len(works)} 部"]
    sent = " ".join(ep.get("palette", "") + " " + " ".join(text(c) + " " + c.get("text", "") for c in ep.get("cues") or [])
                    for ep in episodes).lower()
    errs = []
    for i, w in enumerate(works, 1):
        miss = [k for k in GENRE_FIELDS if not w.get(k)]
        if miss:
            errs.append(f"genre_works 第 {i} 部缺 {miss}")
            continue
        if re.search(r"[\u4e00-\u9fff]", w["style"]):
            errs.append(f"genre_works 第 {i} 部的 style 应是英文的曲风标签和声音特征")
        title = title_of(w["work"])
        if len(title) >= 4 and title in sent:
            errs.append(f"genre_works 第 {i} 部的作品名 {title!r} 出现在 palette 或提示词里，ElevenLabs 会拒绝")
    return errs


def reference_errors(plan, cues):
    refs = plan.get("references") or []
    errs = []
    if not refs:
        errs.append("没有 references")
    sent = " ".join([plan.get("palette", "")] + [text(c) + " " + c.get("text", "") for c in cues]).lower()
    covered = set()
    for i, r in enumerate(refs, 1):
        miss = [k for k in REF_FIELDS if not r.get(k)]
        if miss:
            errs.append(f"references 第 {i} 条缺 {miss}")
            continue
        if re.search(r"[\u4e00-\u9fff]", r["borrow"]) or len([x for x in r["borrow"].split(",") if x.strip()]) < BORROW_MIN:
            errs.append(f"references 第 {i} 条 borrow 应是英文、至少 {BORROW_MIN} 个用逗号隔开的短语")
        title = title_of(r["work"])
        if len(title) >= 4 and title in sent:
            errs.append(f"references 第 {i} 条的作品名 {title!r} 出现在 palette 或提示词里，ElevenLabs 会拒绝")
        covered.update(CUE_ID_RE.findall(r["for"]))
    return errs + [f'{c["name"]} 没有被任何一条 references 的 for 覆盖' for c in cues if c["name"].split("_")[0] not in covered]


def check(plan, suno=False):
    cues = plan.get("cues") or []
    if not cues:
        return ["plan 里没有 cues"]
    errs = []
    for c in cues:
        miss = [k for k in ("name", "duration", "level", "pov", "pov_source", "pov_evidence") if not c.get(k) and c.get(k) != 0]
        if miss:
            errs.append(f'{c.get("name", "?")} 缺字段 {miss}')
    if suno:
        if "negative" in plan or "model" in plan and plan["model"] != MODEL:
            errs.append("Suno 按全剧指定模型，集内不写 negative 或其他模型")
        if not plan.get("episode"):
            errs.append("缺集名")
        for i, c in enumerate(cues):
            try:
                request_for(c)
                if c["duration"] < 10 and (i != len(cues)-1 or c.get("hook") is not True):
                    raise ValueError("短于 10 秒仅适用于集尾 hook=true")
                if any(not isinstance(c.get(k), str) or not c[k].strip() for k in ("from", "to")):
                    raise ValueError("缺少起止原句 from/to")
                if type(c["level"]) is not int or not 0 <= c["level"] <= 6:
                    raise ValueError("level 应为 0–6 整数")
            except (KeyError, ValueError) as exc:
                errs.append(f"{i+1} 号条目 {exc}")
    elif any(k in c for c in cues for k in ("style", "generation_duration", "audios", "videos", "images", "midis")):
        errs.append("Suno 字段需要在全剧顶层指定 model=suno")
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
    errs += reference_errors(plan, cues)
    for i, c in enumerate(cues):
        if not any(t in c["pov"] for t in POV_TYPES):
            errs.append(f'{c["name"]} pov 没写类型（{" / ".join(POV_TYPES)}）')
        tier = TIER_RE.match(c["pov_source"])
        if not tier:
            errs.append(f'{c["name"]} pov_source 应以「第 N 档」开头（N 为 1–4）')
        elif not any(t in c["pov"] for t in TIER_TYPES[tier[1]]):
            errs.append(f'{c["name"]} pov_source 停在第 {tier[1]} 档，pov 的类型应是 {" / ".join(TIER_TYPES[tier[1]])}，现在是 {c["pov"]!r}')
        m = re.match(r"\s*(\d)\s*([^\s；;，,。]+)", c.get("basis", ""))
        bpm = re.search(r"(\d+) ?BPM", text(c))
        if not m or m[2] not in ROLE_BPM:
            errs.append(f'{c["name"]} basis 开头应是「判定表编号 戏剧作用」，戏剧作用取 {"、".join(ROLE_BPM)}')
            continue
        if suno:
            continue
        lo, hi = ROLE_BPM[m[2]]
        if bpm and not lo <= int(bpm[1]) <= hi and "速度跟所借的戏" not in c["basis"]:
            errs.append(f'{c["name"]} {bpm[1]} BPM 不在{m[2]}的 {lo}–{hi} 内，basis 也没写「速度跟所借的戏」')
        if i == 0:
            continue
        a, b = key_of(cues[i - 1]), key_of(c)
        if a and a == b:
            errs.append(f'{cues[i - 1]["name"]}→{c["name"]} 没换调')
    lv = [c["level"] for c in cues]
    peaks = [i for i, x in enumerate(lv) if x == TOP]
    if len(peaks) != 1:
        errs.append(f"规则1 主峰（level {TOP}）有 {len(peaks)} 个，必须正好 1 个")
    total = sum(c["duration"] for c in cues)
    for c in cues:
        if c.get("bed") and c["level"] > BED_MAX:
            errs.append(f'{c["name"]} 是 bed，level {c["level"]} 超过 {BED_MAX}')
        words = len(c.get("prompt", "").split())
        if words > MAX_WORDS:
            errs.append(f'{c["name"]} 提示词 {words} 词，超过 {MAX_WORDS}')
        words = len(c.get("text", "").split())
        if "styles" in c and not TEXT_WORDS[0] <= words <= TEXT_WORDS[1]:
            errs.append(f'{c["name"]} text 有 {words} 词，应为 {TEXT_WORDS[0]}–{TEXT_WORDS[1]} 词')
    print(f"{plan.get('episode', '')} 全集 {total}s，主峰 {[cues[i]['name'] for i in peaks]}")
    return errs


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    except (OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"读不了 plan.json：{e}")
    suno = plan.get("model") == MODEL
    if suno and (not plan.get("episodes") or "negative" in plan):
        sys.exit("Suno 全剧须有 episodes 数组，不设 negative")
    episodes = plan.get("episodes") or [plan]
    errs = genre_errors(plan, episodes) + [f'{ep.get("episode", "?")} {e}' for ep in episodes for e in check(ep, suno)]
    for e in errs:
        print("✗", e)
    print("通过" if not errs else f"{len(errs)} 项不通过")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
