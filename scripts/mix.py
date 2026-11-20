#!/usr/bin/env python3
"""按 plan.json 把各条 BGM 硬压进视频原音轨。

用法: python3 -I mix.py in.mp4 plan.json <音频目录> out.mp4 [--lufs -20]
每条放在自己的 [start, end) 区间，只做: 按 intensity 分档的响度、淡入 0.5 秒、淡出 1 秒，与原声混合(原声不变)。
不对齐镜头、不做交叉过渡，衔接交给剪辑。视频流直接复制。
"""
import argparse
import json
import pathlib
import subprocess

FADE_IN, FADE_OUT = 0.5, 1.0
# 按 intensity 分档偏移基准响度，统一响度会把高潮压平、整集没有起伏
INTENSITY_OFFSET = {"low": -4.0, "mid": 0.0, "high": 4.0}


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("plan")
    ap.add_argument("audio_dir")
    ap.add_argument("out")
    ap.add_argument("--lufs", type=float, default=-20.0)
    a = ap.parse_args()

    cues = json.loads(pathlib.Path(a.plan).read_text())["cues"]
    total = probe_duration(a.video)

    inputs, filters = ["-i", a.video], []
    for i, c in enumerate(cues):
        path = pathlib.Path(a.audio_dir) / f'{c["name"]}.mp3'
        length = min(c["end"], total) - c["start"]
        have = probe_duration(path)
        if have < length:
            raise SystemExit(f"{path.name} 只有 {have:.1f}s，需要 {length:.1f}s，重新生成")
        inputs += ["-i", str(path)]
        filters.append(
            f"[{i + 1}:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I={a.lufs + INTENSITY_OFFSET[c.get('intensity', 'mid')]}:TP=-1,aresample=48000,"
            f"afade=t=in:d={FADE_IN},afade=t=out:st={length - FADE_OUT:.3f}:d={FADE_OUT},"
            f"adelay={int(c['start'] * 1000)}:all=1[c{i}]"
        )
        print(f'{c["name"]}: {c["start"]:.2f}–{c["start"] + length:.2f}s')
    labels = "".join(f"[c{i}]" for i in range(len(cues)))
    filters.append(f"{labels}amix=inputs={len(cues)}:normalize=0:duration=longest[bgm]")
    filters.append("[0:a][bgm]amix=inputs=2:normalize=0:duration=first[a]")

    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters),
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out],
        check=True,
    )
    print("->", a.out)


if __name__ == "__main__":
    main()
