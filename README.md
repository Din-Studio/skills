# drama-bgm

短剧生产流程中的 BGM 规划环节：把一集剧本交给 AI，AI 按 `SKILL.md` 的规则切分音乐段、排强度档、写音乐模型提示词，输出 `plan.json`，交给下游生成音频和剪辑。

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

一集剧本或分镜的纯文本，原样提供，不需要预处理。真实剧本节选（《The Coin Without an Anchor》第 1 集）：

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

`plan.json`，同一集的真实输出（4 条中的第 2 条，本集主峰）：

```json
{
  "palette": "Serious Latin-American crime drama: piano, cello, violin, string section, pizzicato strings, nylon-string Spanish guitar, French horns, double bass on long sustained notes only; close-mic, dry to medium studio room.",
  "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, competing lead, sudden changes",
  "cues": [
    {
      "name": "M02_决心",
      "from": "△Diego看了一眼那部手机，抬手，把那部手机推回Carlos怀里。",
      "to": "△卡点：Diego走下台阶，一个人走进雨里。",
      "duration": 27,
      "level": 6,
      "basis": "3 决心；同场情绪反转：Diego推回手机、宣布银锚会再无老大，Carlos愣住、众人抬头、Carlos肩膀一顿，跟反应者看这份放弃一切去见女儿的决心；台词短、卡点走进雨里，写成主导，本集主峰",
      "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, competing lead",
      "prompt": "TrackType: Music. Violin melody, Latin orchestral drama, resolute, no vocals, 100 BPM, D major, no key change. Violins carry a clear soaring legato melody high throughout, rising phrases, French horns answer the gaps, nylon-string guitar strums, steady timpani pulse, cymbal swell at the climax. Fortissimo, full orchestra, hits full intensity within the first 4 bars. Close-mic, medium room. Holds the peak. For a father choosing his daughter over everything."
    }
  ]
}
```

| 字段 | 含义 | 下游用途 |
|---|---|---|
| `palette` | 本集可用的乐器范围，不进提示词 | 不用 |
| `negative` | 全局排除项；条目里有 `negative` 时整体覆盖它 | 作为模型的负向提示 |
| `name` | 编号 + 情绪 | 文件命名 |
| `from` / `to` | 这条覆盖的第一句、最后一句剧本原句 | 剪辑对到成片位置 |
| `duration` | 按剧本估的秒数 | 决定生成多长 |
| `level` | 强度 0–6，6 为主峰 | 剪辑定音量 |
| `bed` | 没鼓、慢慢铺的条才有，值为 `true` | 剪辑参考 |
| `basis` | 切分依据和理由 | 人工复核 |
| `prompt` | Stable Audio 3 提示词；ElevenLabs 时换成 `styles` + `text` | 调音乐模型 |

## check.py 检查什么

| # | 规则 |
|---|---|
| 1 | 相邻两条 `level` 至少差 2 档 |
| 2 | 主峰前一条至少比主峰低 4 档 |
| 3 | 一集只有一个主峰（level 6） |
| 4 | `bed` 条 `duration` 合计不超过全集一半 |
| 5 | `bed` 条 `level` 只能 0–2 |
| 6 | 每条 `prompt` 不超过 70 个英文词 |

另外，缺字段或 JSON 格式错误也会报错。切分对不对、情绪和乐器选得好不好，由 AI 按 `SKILL.md` 判断，脚本不查。
