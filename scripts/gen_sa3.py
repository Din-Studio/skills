#!/usr/bin/env python3
"""按 plan.json 并发调用 fal Stable Audio 3 生成每条 BGM。

用法: FAL_KEY=... python3 -I gen_sa3.py plan.json <输出目录> [--only 名称 ...]
每条时长 = ceil((end - start) × 1.2 + 2.5) 秒，提示词末尾拼上 plan.palette。
已存在的音频不覆盖：先改名为 <名称>.r<N>.mp3 备份，再写新文件。
每次生成追加一行到 <输出目录>/generation-log.jsonl（提示词、参数、费用、sha256）。
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import pathlib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ENDPOINT = "https://fal.run/fal-ai/stable-audio-3/medium/text-to-audio"
MODEL = "fal-ai/stable-audio-3/medium/text-to-audio"
PRICE_USD = 0.0376  # 每条，与时长无关
MARGIN, SLACK = 2.5, 1.2  # 时长从剧本估算，多留 20% + 2.5 秒给下游按真实秒数裁剪


def post(url, body, key):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def backup(path):
    """把已有文件改名为 .r<N>.mp3，返回备份名；不存在时返回 None。"""
    if not path.exists():
        return None
    n = 1
    while (dst := path.with_name(f"{path.stem}.r{n}{path.suffix}")).exists():
        n += 1
    path.rename(dst)
    return dst.name


def gen(cue, plan, out, key):
    duration = math.ceil((cue["end"] - cue["start"]) * SLACK + MARGIN)
    prompt = f'{cue["prompt"].strip()} {plan.get("palette", "")}'.strip()
    body = {
        "prompt": prompt,
        "duration": duration,
        "negative_prompt": cue.get("negative", plan.get("negative", "")),
        "output_format": "mp3",
        "bitrate": "192k",
    }
    try:
        res = post(ENDPOINT, body, key)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'{cue["name"]}: HTTP {e.code} {e.read()[:500]!r}')
    with urllib.request.urlopen(res["audio"]["url"], timeout=300) as r:
        data = r.read()
    path = out / f'{cue["name"]}.mp3'
    old = backup(path)
    path.write_bytes(data)
    return {
        "time": datetime.datetime.now().isoformat(timespec="seconds"),
        "model": MODEL,
        "file": path.name,
        "replaced": old,
        "sha256": hashlib.sha256(data).hexdigest(),
        "cost_usd": PRICE_USD,
        "seed": res.get("seed"),
        **body,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--only", nargs="+", help="只生成这些名称的条目")
    a = ap.parse_args()
    key = os.environ.get("FAL_KEY")
    if not key:
        raise SystemExit("FAL_KEY 未设置")
    plan = json.loads(pathlib.Path(a.plan).read_text())
    cues = [c for c in plan["cues"] if not a.only or c["name"] in a.only]
    if a.only and len(cues) != len(a.only):
        raise SystemExit(f"--only 里有 plan 中不存在的名称: {a.only}")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool, open(out / "generation-log.jsonl", "a") as log:
        for rec in pool.map(lambda c: gen(c, plan, out, key), cues):
            log.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(rec["file"], f'{rec["duration"]}s', f'备份 {rec["replaced"]}' if rec["replaced"] else "")


if __name__ == "__main__":
    main()
