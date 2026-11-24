# drama-bgm

短剧生产流程中的 BGM 规划环节：把整部编剧稿（一集或多集）一次交给 AI，AI 按 `SKILL.md` 逐集走四步——情绪视角、情绪、浓度（强度档）、提示词，一次输出全部集的 `plan.json`，交给下游生成音频和剪辑。

本 README 给接入的人看；AI 只读 `SKILL.md`。

## 目录

```
drama-bgm/
├── SKILL.md          规则本体，注入给 AI（Agent Skills 规范的必需文件）
├── README.md         本文件
└── scripts/
    └── check.py      检查 plan.json 的硬规则，只用 Python 标准库
```

## 负责与不负责

- 负责：从剧本判断每段该配什么音乐，写 Stable Audio 3（默认）或 ElevenLabs Music 的提示词。
- 不负责：音效/拟音、生成音频文件、压制进视频、对时、衔接与转场、音量、带歌词的歌曲。

## 接入流程

```
剧本 ──▶ AI（注入 SKILL.md）──▶ plan.json ──▶ check.py ──通过──▶ 下游生成音频、剪辑
                ▲                                 │
                └──────── 不通过：把报错连同 plan 发回 AI 修改
```

1. 把 `SKILL.md` 作为系统提示或 skill 注入 AI，剧本作为输入。要用 ElevenLabs 时在输入里写明。
2. AI 只输出 plan.json 的 JSON 本身。
3. 运行 `python3 scripts/check.py plan.json`。退出码 0 为通过；非 0 时逐条打印违规项，把输出连同上一版 plan 发回 AI，AI 按 `SKILL.md` 第 8 节在原 plan 上修改。
4. 下游按条取 `prompt` 和 `duration` 调音乐模型，按 `from` / `to` 对到成片位置，按 `level` 定音量。

## 输入

整部编剧稿或分镜的纯文本，一集或多集都可以，原样一次提供，不需要预处理。可以附带项目定位（画风、上映地区、平台形态、目标受众、题材类型、偏好曲风），不给的项由 AI 从剧本推断，例如：

```text
项目定位：真人写实；南美上映的竖屏短剧；都市黑帮，复仇、护女。
```

真实剧本节选（《The Coin Without an Anchor》第 1 集）：

```
第 1 集 / Episodio 1
外. 监狱大门 - 夜
人物：Diego、Carlos、银锚会成员
【字幕：圣托马斯近郊 重刑监狱】
△暴雨。探照灯的光柱扫过灰色高墙。
△铁门在液压声里，缓缓分开一道缝。
△几十个男人站在雨里，全部脱帽，低着头。
Carlos（低声）：Boss. Thirteen years. The men, the cars, the turf — all still here.
△Diego看了一眼那部手机，抬手，把那部手机推回Carlos怀里。
Diego： It's over.
……
```

## 输出

`plan.json`，按 v9.9 格式整理的同一集输出（4 条中的第 2 条，本集主峰）：

```json
{
  "episodes": [
    {
      "episode": "第 1 集",
      "palette": "Live-action South American gangster revenge drama, serious. Preferred: trap, orchestral film score. Genres: dark trap, trap, orchestral film score. Cello, violin, nylon-string guitar for South American colour, piano, strings, synth lead; close-mic, dry near-field production.",
      "negative": "lyrics",
      "cues": [
        {
          "name": "M02_决心",
          "from": "△Diego看了一眼那部手机，抬手，把那部手机推回Carlos怀里。",
          "to": "△卡点：Diego走下台阶，一个人走进雨里。",
          "duration": 27,
          "level": 6,
          "pov": "Diego（主角）",
          "pov_evidence": "Diego（平静）： Cars go home. Men go home. As of today, the Silver Anchor has no boss named Diego.",
          "basis": "3 决心；同场情绪反转，Diego 放下一切去见女儿，本集主峰",
          "prompt": "TrackType: Music. Violin melody, orchestral film score, resolute, no vocals, 100 BPM, D major, no key change. Violins carry a clear soaring legato melody high throughout, rising phrases, French horns answer the gaps, nylon-string guitar strums, steady timpani pulse, cymbal swell at the climax. Fortissimo, full orchestra, hits full intensity within the first 4 bars. Close-mic, medium room. Holds the peak. For a father choosing his daughter over everything."
        }
      ]
    }
  ]
}
```

| 字段 | 含义 | 下游用途 |
|---|---|---|
| `episodes` / `episode` | 每集一项，集名取剧本原文 | 按集拆分 |
| `palette` | 本剧偏好曲风（`Preferred`）、本集用到的曲风、乐器和录音空间，不进提示词 | 人工复核曲风 |
| `negative` | 固定 `lyrics`，只排除歌词 | SA3 传 `negative_prompt`；ElevenLabs 拼进提示词末尾 |
| `name` | 编号 + 情绪 | 文件命名 |
| `from` / `to` | 这条覆盖的第一句、最后一句剧本原句 | 剪辑对到成片位置 |
| `duration` | 按剧本估的秒数 | 决定生成多长 |
| `level` | 强度 0–6，6 为主峰 | 剪辑定音量 |
| `bed` | 没鼓、慢慢铺的条才有，值为 `true` | 剪辑参考 |
| `pov` / `pov_evidence` | 这一条的情绪视角及依据的剧本原句 | 人工复核 |
| `basis` | 切分依据、理由和偏好推导（视角 × 情绪 × level → 曲风） | 人工复核 |
| `prompt` | Stable Audio 3 提示词；ElevenLabs 时换成 `styles` + `text` | 调音乐模型 |

## check.py 检查什么

| # | 规则 |
|---|---|
| 1 | 相邻两条 `level` 至少差 2 档 |
| 2 | 主峰前一条至少比主峰低 4 档 |
| 3 | 每集只有一个主峰（level 6），多集逐集检查 |
| 4 | `bed` 条 `duration` 合计不超过全集一半 |
| 5 | `bed` 条 `level` 只能 0–2 |
| 6 | 每条 `prompt` 不超过 70 个英文词 |
| 7 | 每条有 `pov`、`pov_evidence` |
| 8 | `negative` 只有 `lyrics`，条目不单独写；palette 有 `Preferred` |

另外，缺字段或 JSON 格式错误也会报错。切分对不对、情绪和乐器选得好不好，由 AI 按 `SKILL.md` 判断，脚本不查。
