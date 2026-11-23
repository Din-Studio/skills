#!/usr/bin/env python3
"""按 plan.json 把各条 BGM 硬压进视频原音轨。

用法: python3 -I mix.py in.mp4 plan.json <音频目录> out.mp4 [--peak -16]
每条放在自己的 [start, end) 区间，只做: 按 level 定响度、淡入 0.5 秒、淡出 1 秒，与原声混合(原声不变)。
不对齐镜头、不做交叉过渡，衔接交给剪辑。视频流直接复制。
同时输出纯 BGM 轨 <out>.bgm.wav，给 check.py 自查用。
"""
import argparse
import json
import pathlib
import subprocess

FADE_IN, FADE_OUT = 0.5, 1.0
STEP_LU = 2.0   # 1 档 = 2 LU
TOP_LEVEL = 6   # level 0..6，6 = 主峰


def level_lufs(level, peak):
    return peak - STEP_LU * (TOP_LEVEL - level)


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
    ap.add_argument("--peak", type=float, default=-16.0, help="level 6（主峰）的响度 LUFS")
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
        lufs = level_lufs(c["level"], a.peak)
        filters.append(
            f"[{i + 1}:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I={lufs}:TP=-1,aresample=48000,"
            f"afade=t=in:d={FADE_IN},afade=t=out:st={length - FADE_OUT:.3f}:d={FADE_OUT},"
            f"adelay={int(c['start'] * 1000)}:all=1[c{i}]"
        )
        print(f'{c["name"]}: {c["start"]:.2f}–{c["start"] + length:.2f}s  level {c["level"]} → {lufs} LUFS')
    labels = "".join(f"[c{i}]" for i in range(len(cues)))
    filters.append(f"{labels}amix=inputs={len(cues)}:normalize=0:duration=longest,asplit[bgm][stem]")
    filters.append("[0:a][bgm]amix=inputs=2:normalize=0:duration=first[a]")

    stem = f"{a.out}.bgm.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters),
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out,
         "-map", "[stem]", "-t", f"{total:.3f}", stem],
        check=True,
    )
    print("->", a.out, "+", stem)


if __name__ == "__main__":
    main()
