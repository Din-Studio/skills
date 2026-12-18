"""Suno B 版。导出单条网关请求或按剪辑长度裁切本地候选。全程离线。"""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

MODEL = "suno"
MIN_SECONDS = 16


def generation_duration(duration):
    if type(duration) is not int or not 1 <= duration <= 45:
        raise ValueError("duration 必须为 1–45 的整数秒")
    return max(MIN_SECONDS, duration)


def request_for(cue):
    seconds = generation_duration(cue["duration"])
    if "generation_duration" in cue and (type(cue["generation_duration"]) is not int
                                         or cue["generation_duration"] != seconds):
        raise ValueError(f"generation_duration 与规则不符，应为 {seconds}")
    style = cue.get("style")
    if not isinstance(style, str) or not 1 <= len(style.strip()) <= 1000:
        raise ValueError("style 必须为 1–1000 字符的非空描述")
    if any(k in cue for k in ("negative", "styles", "text", "prompt")):
        raise ValueError("Suno 纯音乐只使用 style，不混用旧版字段或歌词")
    return {"model_id": "Suno", "input_data": {
        "operation": "generate", "version": "v6", "custom": True, "instrumental": True,
        "duration": seconds, "style": style.strip()
    }}


def export(plan):
    if plan.get("model") != MODEL:
        raise ValueError('计划顶层需要 "model": "suno"')
    for ep in plan["episodes"]:
        for cue in ep["cues"]:
            yield {"episode": ep["episode"], "name": cue["name"],
                   "duration": cue["duration"], "request": request_for(cue)}


def crop(src, dest, target, offset=0):
    if not (math.isfinite(target) and 0 < target <= 45 and math.isfinite(offset) and offset >= 0):
        raise ValueError("裁切时长须在 (0,45]，起点须为非负秒数")
    if dest.suffix.lower() != ".wav" or dest.exists():
        raise ValueError("请指定新的 WAV 路径")
    length = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(src)]))
    if not math.isfinite(length) or offset + target > length + 0.001:
        raise ValueError("候选长度不足，请改用另一首或调整起点")
    # 解码后精确到采样点。编码器延迟可能使探测时长略大于有效音频。
    frames = round(target * 48000)
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-ss", str(offset), "-i", str(src),
        "-t", str(target), "-vn", "-ar", "48000", "-ac", "2", "-f", "s16le", "-"])
    if len(pcm) < frames * 4:
        raise ValueError("有效音频太短，请改用另一首或调整起点")
    subprocess.run(["ffmpeg", "-n", "-v", "error", "-f", "s16le", "-ar", "48000",
                    "-ac", "2", "-i", "-", str(dest)], input=pcm[:frames * 4], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="op", required=True)
    subs.add_parser("requests").add_argument("plan", type=Path)
    cut = subs.add_parser("crop")
    cut.add_argument("src", type=Path)
    cut.add_argument("dest", type=Path)
    cut.add_argument("seconds", type=float)
    cut.add_argument("--offset", type=float, default=0)
    args = parser.parse_args()
    try:
        if args.op == "requests":
            subprocess.run([sys.executable, str(Path(__file__).with_name("check.py")),
                            str(args.plan)], stdout=sys.stderr, check=True)
            print(json.dumps(list(export(json.loads(args.plan.read_text(encoding="utf-8")))),
                             ensure_ascii=False, indent=2))
        else:
            crop(args.src, args.dest, args.seconds, args.offset)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
