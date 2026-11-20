#!/usr/bin/env python3
"""按 plan.json 并发调用 fal Stable Audio 3 生成每条 BGM。

用法: FAL_KEY=... python3 -I gen_sa3.py plan.json <输出目录>
每条时长 = ceil(end - start + 2.5) 秒，提示词末尾拼上 plan.palette。
"""
import json
import math
import os
import pathlib
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ENDPOINT = "https://fal.run/fal-ai/stable-audio-3/medium/text-to-audio"
MARGIN = 2.5  # 生成时长余量，避免模型实际时长略短于区间


def post(url, body, key):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Key {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def gen(cue, plan, out, key):
    duration = math.ceil(cue["end"] - cue["start"] + MARGIN)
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
    path = out / f'{cue["name"]}.mp3'
    with urllib.request.urlopen(res["audio"]["url"], timeout=300) as r:
        path.write_bytes(r.read())
    return f'{path.name} {duration}s'


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    key = os.environ.get("FAL_KEY")
    if not key:
        raise SystemExit("FAL_KEY 未设置")
    plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda c: gen(c, plan, out, key), plan["cues"]):
            print(line)


if __name__ == "__main__":
    main()
