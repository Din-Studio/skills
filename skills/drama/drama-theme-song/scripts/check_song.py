#!/usr/bin/env python3
"""检查主题曲歌曲 json 的歌词、模型字段和 MV 交接表是否符合 SKILL.md 的规则。

用法：python3 check_song.py song.json [song2.json ...]
model 为 seed-audio-1.5（默认）时查 prompt；为 suno 时查 style、duration、vocal_gender，
写了参考素材（audios/videos/images/midis 之一）时改查素材，且不写 duration、vocal_gender；
有 mv 字段时另查 handoff 交接表。有错误时退出码 1；只有提醒时退出码 0。
"""
import json
import re
import sys

VOCAL_TAGS = {"Verse", "Pre-Chorus", "Chorus", "Final Chorus"}
# Suno 标签照 Canvas MV Agent 模板写，如 [VERSE — SING]，按大写比对；器乐段下不写词
SUNO_VOCAL_TAGS = {"VERSE", "PRE-CHORUS", "CHORUS", "FINAL CHORUS"}
SUNO_INSTRUMENTAL_TAGS = {"INTRO", "INSTRUMENTAL BREAK", "OUTRO"}
# 上游 duration=12 会返回 112–156 秒的歌（工单 TK-261214-G88NS55H），和 drama-bgm 一样从 16 起
SUNO_MIN_SECONDS = 16
SUNO_MAX_SECONDS = 360
# 网关 Suno 参考生成的四类素材：字段名、最多条数、直链后缀，四类只能选一类
SUNO_MEDIA = {"audios": (4, (".mp3", ".wav")), "videos": (1, (".mp4", ".mov", ".webm")),
              "images": (5, (".jpg", ".jpeg", ".png", ".webp", ".bmp")), "midis": (1, (".mid", ".midi"))}
# 副歌句尾落在这些可无限拉长的元音上，模型会往上冲高音长音，实测在 deny/lie/tonight/sky/heart/before 上唱呲
OPEN_END_EN = re.compile(r"(ight|igh|ie|y|ay|ee|oo|ow|ore|ire|ine|ime|art|ear|air)$")


def check_seed(d, errors):
    if not isinstance(d.get("prompt"), str) or not d["prompt"].strip():
        errors.append("Seed Audio 缺 prompt，按 references/seed-audio.md 模板写")
        return
    prompt = d["prompt"]
    m = re.search(r"总时长\s*(\d+)\s*秒", prompt)
    if not m:
        errors.append("prompt 要写「总时长 N 秒」，否则时长由模型自己定")
    elif int(m.group(1)) > d["target_seconds"]:
        errors.append(f"prompt 里的总时长 {m.group(1)} 秒超过 target_seconds")
    if d.get("reference_audio") and "@音频1" not in prompt:
        errors.append("带了 reference_audio，prompt 里要用 @音频1 绑定歌手")
    if "旋律演唱" not in prompt:
        errors.append("没写「全程用旋律演唱，不是朗读」，Seed Audio 可能念出来")
    if "不转调" not in prompt:
        errors.append("没写「全曲不转调」：最后副歌升调会把主唱推出舒适音区")
    if "不要高音长音" not in prompt or "合唱" not in prompt:
        errors.append("没写「不要高音长音」并把高音长音交给合唱：副歌句尾会被唱成高音长音而破音")
    if len(prompt) + len(d["lyrics"]) > 10000:
        errors.append(f"prompt 连同歌词超过 10000 字符：{len(prompt) + len(d['lyrics'])}")
    stamps = [(float(x), float(y)) for x, y in re.findall(r"\[(\d+(?:\.\d+)?)s:(\d+(?:\.\d+)?)s\]", prompt)]
    if not stamps:
        errors.append("没有 [起s:止s] 时间戳分段：实测不写时段落拖、节奏平")
        return
    if stamps[0][0] != 0:
        errors.append(f"第一段时间戳要从 0s 开始，现在从 {stamps[0][0]:g}s")
    for (_, end), (start, _) in zip(stamps, stamps[1:]):
        if start != end:
            errors.append(f"时间戳没有首尾相接：{end:g}s 之后下一段从 {start:g}s 开始")
    if m and stamps[-1][1] != int(m.group(1)):
        errors.append(f"最后一段结束于 {stamps[-1][1]:g}s，不等于总时长 {m.group(1)} 秒")


def check_suno(d, errors):
    if "prompt" in d or "reference_audio" in d:
        errors.append("Suno 歌曲不写 prompt 和 reference_audio：lyrics 原样作为请求的 prompt，Suno 不接受参考音色")
    kinds = [k for k in SUNO_MEDIA if k in d]
    if len(kinds) > 1:
        errors.append(f"参考素材 {kinds} 只能选一类")
    elif kinds:
        limit, exts = SUNO_MEDIA[kinds[0]]
        urls = d[kinds[0]]
        if not isinstance(urls, list) or not 1 <= len(urls) <= limit:
            errors.append(f"{kinds[0]} 要是 1–{limit} 条链接的数组")
        else:
            errors += [f"{kinds[0]} 只收 http(s) 直链，后缀为 {'、'.join(exts)}：{u}" for u in urls
                       if not str(u).split("?")[0].lower().startswith(("http://", "https://"))
                       or not str(u).split("?")[0].lower().endswith(exts)]
        if "duration" in d or "vocal_gender" in d:
            errors.append("参考生成是非自定义模式，不能指定时长和歌手性别：不写 duration、vocal_gender，声线写进 style")
    else:
        dur = d.get("duration")
        if type(dur) is not int or not SUNO_MIN_SECONDS <= dur <= SUNO_MAX_SECONDS:
            hint = "（上游 duration=12 会返回 112–156 秒的歌，短版按 16 秒请求）" \
                if type(dur) in (int, float) and dur < SUNO_MIN_SECONDS else ""
            errors.append(f"duration 要是 {SUNO_MIN_SECONDS}–{SUNO_MAX_SECONDS} 的整数，现在是 {dur!r}{hint}")
        elif dur > max(SUNO_MIN_SECONDS, d["target_seconds"]):
            errors.append(f"duration {dur} 超过 target_seconds {d['target_seconds']}")
        if d.get("vocal_gender") not in ("Male", "Female"):
            errors.append(f"vocal_gender 只能是 Male 或 Female，现在是 {d.get('vocal_gender')!r}")
    style = d.get("style")
    if not isinstance(style, str) or not 1 <= len(style.strip()) <= 1000:
        errors.append("style 要是 1–1000 字符的描述")
    if len(d["title"]) > 80:
        errors.append(f"title 超过 80 字符：{len(d['title'])}")
    if len(d["lyrics"]) > 5000:
        errors.append(f"lyrics 超过 5000 字符：{len(d['lyrics'])}")


def parse_sections(lyrics, lang, suno, errors, warns):
    """返回 [(标签名, [每行长度], [每行文本], 标签原文)]。"""
    allowed = SUNO_VOCAL_TAGS | SUNO_INSTRUMENTAL_TAGS if suno else VOCAL_TAGS
    sections, cur = [], None
    for n, raw in enumerate(lyrics.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        m = re.fullmatch(r"\[(.+)\]", line)
        if m:
            # Suno 标签后用「 — 」或「 - 」接说明，如 [Instrumental Break - TWO FULL BARS, NO VOCALS]
            name = re.split(r"\s+[-—–]\s+", m.group(1), maxsplit=1)[0].strip().upper() if suno else m.group(1)
            if name not in allowed:
                errors.append(f"第 {n} 行标签 [{m.group(1)}] 不在允许列表 {sorted(allowed)}")
            cur = (name, [], [], m.group(1))
            sections.append(cur)
            continue
        if cur is None:
            errors.append(f"第 {n} 行歌词前没有段落标签：{line}")
            continue
        if cur[0] in SUNO_INSTRUMENTAL_TAGS:
            errors.append(f"第 {n} 行写在器乐段 [{cur[0]}] 下，器乐段不写词：{line}")
            continue
        if re.search(r"[(（].*[)）]|[:：]", line):
            warns.append(f"第 {n} 行像说明文字，标签外不要写说明：{line}")
        if lang == "zh":
            size = len(re.sub(r"[\s，。,.!！?？、]", "", line))
            if not 4 <= size <= 12:
                errors.append(f"第 {n} 行 {size} 字，中文每行要 4–12 字：{line}")
        else:
            size = len(line.split())
            if size > 10:
                errors.append(f"第 {n} 行 {size} 词，英文每行不超过 10 词：{line}")
        cur[1].append(size)
        cur[2].append(line)
    return sections


def normalize(text):
    return " ".join(text.replace("’", "'").lower().split())


def check_mv(d, sections, suno, errors):
    if d["mv"] not in ("A", "B"):
        errors.append(f"mv 只能是 A（剧情版）或 B（节拍版），现在是 {d['mv']!r}")
    h = d.get("handoff")
    if not isinstance(h, dict):
        errors.append("MV 要写 handoff 交接表，见 references/mv.md")
        return
    for k in ("story", "singer"):
        if not isinstance(h.get(k), str) or not h[k].strip():
            errors.append(f"handoff.{k} 要写：story 是一句话情感线，singer 是谁唱给谁")
    forbid = h.get("forbid")
    if not isinstance(forbid, list) or not forbid or not all(isinstance(x, str) and x.strip() for x in forbid):
        errors.append("handoff.forbid 要列出至少一条不能唱出来的事实")
    groups = h.get("groups")
    if not isinstance(groups, list) or not groups:
        errors.append("handoff.groups 要按动作组写，至少一组")
        return
    if suno:
        # 参考生成不指定时长，交接表按 target_seconds 规划，成品长度以实测为准
        end = d.get("duration", d["target_seconds"])
    else:
        m = re.search(r"总时长\s*(\d+)\s*秒", d.get("prompt") or "")
        end = int(m.group(1)) if m else None
    cursor, ids, body, pos = 0, set(), normalize(d["lyrics"]), 0
    for g in groups:
        gid = g.get("id")
        if not all(isinstance(g.get(k), str) and g[k].strip() for k in ("id", "action", "feeling")) \
                or not isinstance(g.get("line"), str):
            errors.append(f"交接组 {gid!r} 要写 id、action、feeling 和 line（器乐组 line 写空串）")
            continue
        if gid in ids:
            errors.append(f"交接组 id 重复：{gid}")
        ids.add(gid)
        sec = g.get("seconds")
        if not (isinstance(sec, list) and len(sec) == 2 and all(type(x) in (int, float) for x in sec)):
            errors.append(f"交接组 {gid} 的 seconds 要写成 [起秒, 止秒]，现在是 {sec!r}")
        else:
            if sec[0] != cursor or sec[0] >= sec[1]:
                errors.append(f"交接组 {gid} 的 seconds 要从 {cursor:g} 秒接上一组，且起点小于终点，现在是 {sec!r}")
            cursor = sec[1]
        for part in g["line"].split(" / "):
            part = normalize(part)
            if not part:
                continue
            at = body.find(part, pos)
            if at < 0:
                errors.append(f"交接组 {gid} 的拟词没有按顺序出现在 lyrics 里：{part}")
            else:
                pos = at + len(part)
    if type(end) in (int, float) and cursor != end:
        errors.append(f"交接表结束于 {cursor:g} 秒，要覆盖到整首歌的 {end} 秒")
    if suno:
        breaks = [s[3].upper() for s in sections if s[0] == "INSTRUMENTAL BREAK"]
        if not any("NO VOCALS" in b and re.search(r"\b(TWO FULL BARS|ONE FULL BAR)\b", b) for b in breaks):
            errors.append("MV 要在歌词里留器乐窗：[Instrumental Break - TWO FULL BARS ..., NO VOCALS]（台词很短可用 ONE FULL BAR）")


def check(path):
    errors, warns = [], []
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"读不了 json：{e}"], []
    missing = [k for k in ("title", "lang", "target_seconds", "lyrics") if k not in d]
    if missing:
        return [f"缺字段 {', '.join(missing)}"], []
    model = d.get("model", "seed-audio-1.5")
    if model not in ("seed-audio-1.5", "suno"):
        return [f"model 只能是 seed-audio-1.5 或 suno，现在是 {model!r}"], []
    suno = model == "suno"
    if d["lang"] not in ("zh", "en"):
        errors.append(f"lang 只能是 zh / en，现在是 {d['lang']}")

    if suno:
        check_suno(d, errors)
    else:
        check_seed(d, errors)
    sections = parse_sections(d["lyrics"], d["lang"], suno, errors, warns)

    chorus = [s for s in sections if s[0].upper() in ("CHORUS", "FINAL CHORUS") and s[2]]
    if not chorus:
        errors.append("没有 [Chorus]")
    else:
        hook = chorus[0][2][0]
        if sum(line.count(hook) for s in sections for line in s[2]) < 2:
            warns.append(f"副歌第一句（hook）只出现一次，建议重复：{hook}")

    # 句尾闭口规则来自 Seed Audio 的破音实测，Suno 照 Canvas MV Agent 原样写，不查
    if d["lang"] == "en" and not suno:
        risky = [line for s in chorus for line in s[2]
                 if OPEN_END_EN.search(re.sub(r"[^a-z]", "", line.split()[-1].lower()))]
        if risky:
            errors.append(f"副歌有 {len(risky)} 句句尾是可拉长的开口元音，容易被唱成高音长音而破音，改成短促闭口收尾：{risky}")

    for name, sizes, _, _ in sections:
        if len(sizes) >= 2 and max(sizes) - min(sizes) > 4:
            warns.append(f"[{name}] 各行长短差 {max(sizes) - min(sizes)}，同段要相近：{sizes}")

    total = sum(len(s[2]) for s in sections)
    if d["target_seconds"] <= 90 and total > 18:
        warns.append(f"共 {total} 行歌词，90 秒以内建议 14–16 行")

    if "mv" in d:
        check_mv(d, sections, suno, errors)
    return errors, warns


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    bad = False
    for p in sys.argv[1:]:
        errors, warns = check(p)
        print(f"== {p}: {'不通过' if errors else '通过'}")
        for e in errors:
            print("  错误：" + e)
        for w in warns:
            print("  提醒：" + w)
        bad |= bool(errors)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
