# drama-bgm

## Suno V6 分段模式（9.20.0-rc.1）

在输入指定「Suno」「Suno V6」或「Suno B 版」。省略模型沿用 ElevenLabs。下文旧版字段和网关示例适用于 ElevenLabs 与 SA3。Suno 计划在顶层指定 `model: "suno"`，每段用 `style` 和整数 `duration`，可附带 `generation_duration`（写了必须等于 max(16, duration)）。导出时始终按原时长重算并检查。Python 3.9+，裁切另需 ffmpeg 和 ffprobe。

```bash
python3 scripts/check.py plan.json
python3 scripts/suno.py requests plan.json > requests.json
python3 scripts/suno.py crop candidate.mp3 cue.wav 12 --offset 0
```

上述命令均离线。导出数组每项的 `request` 才是发送到灵影网关 `POST /gateway/v1/audios/generations` 的完整请求体，模型是统一入口 `Suno`（旧的「Suno 音乐生成」已下线）。操作固定为 `generate`，模式固定为 v6、自定义、纯音乐，网关字段为单数 style。按次计费，约 0.51 元一次，与时长无关。每段只有一个请求，输入时长至少 16 秒。段里写了参考素材（`audios`、`videos`、`images`、`midis` 之一）时，导出非自定义的参考生成请求：不带时长，MIDI 用 v6.1，只有 KIE 路线能接纯音乐参考，回来的长度不受控（实测 88–94 秒），按下面的裁切办法截取。参考音频每次约 0.58 元，其余参考 0.51 元。调用方保存 task_id 并轮询，读取 `data.result.extra_data.tracks[]`，保存所有候选。单读 url 会漏掉第二首。片段首选可用的第一首，允许人工改选，不额外付费重抽。

按成片实长裁切。用 --offset 指定保留段起点，单位秒。目标为 12 秒就输出 12 秒 WAV；实际只有 11.5 秒时可传 11.5。脚本不改变速度，不覆盖文件，不自动填静音。实长不足时更换候选。显著超长时先试听再选起点。结尾有重拍或悬念时优先从结尾反算。淡入淡出与对白混音留给剪辑。16 秒是经验保护值，无法保证供应商返回的长度。

短剧生产流程中的 BGM 规划环节：把整部编剧稿（一集或多集）一次交给 AI，AI 按 `SKILL.md` 先用同题材的代表影视作品定全剧曲风，再逐集走五步——情绪视角（优先主角）、情绪、浓度（强度档）、按情节找对标的经典桥段、提示词，一次输出全部集的 `plan.json`，交给下游生成音频和剪辑。

本 README 给接入的人看；AI 读 `SKILL.md`，再按它的指引只读所选模型的规则文件。

## 目录

```
drama-bgm/
├── SKILL.md          规则本体，注入给 AI（Agent Skills 规范的必需文件）
├── reference/
│   ├── prompt-common.md     ElevenLabs 与 SA3 共用的提示词写法（情绪、力度、调与弧线）
│   ├── model-elevenlabs.md  ElevenLabs Music 的字段与写法（默认）
│   ├── model-sa3.md         Stable Audio 3 的字段与写法
│   ├── model-suno.md        Suno V6 的字段与写法
│   └── review-emotion.md    可选的情绪复核：剧本 + plan.json → 复核意见
├── README.md         本文件
├── CHANGELOG.md      版本记录
└── scripts/
    ├── check.py      检查 plan.json 的硬规则，只用 Python 标准库
    └── suno.py       Suno 计划导出网关请求、按剪辑长度裁切候选（离线）
```

## 负责与不负责

- 负责：从剧本判断每段该配什么音乐，写 ElevenLabs Music（默认）、Stable Audio 3 或 Suno V6 的提示词。
- 不负责：音效/拟音、生成音频文件、压制进视频、对时、衔接与转场、音量、带歌词的歌曲。

## 接入流程

```
剧本 ──▶ AI（注入 SKILL.md）──▶ plan.json ──▶ check.py ──通过──▶ 下游生成音频、剪辑
                ▲                                 │
                └──────── 不通过：把报错连同 plan 发回 AI 修改
```

1. 把 `SKILL.md` 作为系统提示或 skill 注入 AI，剧本作为输入。要用 SA3 或 Suno 时在输入里写明。
2. AI 只输出 plan.json 的 JSON 本身。
3. 运行 `python3 scripts/check.py plan.json`。退出码 0 为通过；非 0 时逐条打印违规项，把输出连同上一版 plan 发回 AI，AI 按 `SKILL.md` 第 6 节在原 plan 上修改。
4. 下游按模型取字段（SA3 的 `prompt`、ElevenLabs 的 `styles` + `text`；Suno 用 `scripts/suno.py requests` 导出）和 `duration` 调音乐模型，按 `from` / `to` 对到成片位置，按 `level` 定音量。

### 情绪复核（可选）

在第 3 步通过之后、第 4 步之前，把剧本和 `plan.json` 交给另一次 AI 调用，注入 `reference/review-emotion.md`。它站在主角的位置把每条的情绪对着剧本重读一遍，第一行回 `通过` 或 `需要修改`，需要修改时逐条写哪一条、依据哪句原文、建议怎么改。把意见连同 plan 发回写 plan 的 AI，按 `SKILL.md` 第 6 节修改，改完重跑 `check.py`。

复核只读文字，不需要音频，接入方不必具备播放或分析 BGM 的能力。怎么判断交给复核的模型，提示词只列了要问的几件事，没有打分表。

### 调用灵影网关生成音频

两个模型已上线灵影网关，用 sk- API Key 调用，异步任务：

| 模型 | model_id | duration 范围 |
|---|---|---|
| Stable Audio 3（BGM） | `2a365fc2-2f0a-4782-a535-5c819a8f7aec` | 1–380 秒 |
| ElevenLabs Music v2.5（BGM） | `5c07c007-662a-4276-998c-dd8b407772aa` | 3–300 秒 |

```bash
# 提交：每条 cue 一个请求（默认 ElevenLabs）。prompt = cue.styles 用逗号连接 + ". " + cue.text，duration 取 cue.duration
curl -X POST https://lingying-gateway.echojoy.cn/gateway/v1/audios/generations \
  -H "Authorization: Bearer $LY_API_KEY" -H "Content-Type: application/json" \
  -d '{"model_id":"5c07c007-662a-4276-998c-dd8b407772aa","input_data":{"prompt":"orchestral film score, cold, 76 BPM, F# minor, instrumental, ... Start with ...","negative_prompt":"lyrics","duration":21}}'
# 查询：status 为 success 时 data.result.url 是 mp3 下载链接
curl https://lingying-gateway.echojoy.cn/gateway/v1/tasks/<task_id> -H "Authorization: Bearer $LY_API_KEY"
```

- ElevenLabs（默认）的 plan 条目是 `styles` + `text`：拼成 `"<styles 用逗号连接>. <text>"` 作 prompt，`negative_prompt` 传 `lyrics`，网关会拼成 `No lyrics.`。
- 指定 SA3 时 plan 条目是 `prompt`，换成 SA3 的 model_id，prompt 取 `cue.prompt`，不传 `negative_prompt`（它不生成歌词）。
- `ly audio` CLI 目前不支持 audio 类型模型，请直接调 HTTP 接口。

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

`plan.json`，v9.18 对上面这集的实际输出，节选前 2 条（4 条中的第 1、2 条，第 2 条是本集主峰）：

```json
{
  "episodes": [
    {
      "episode": "第 1 集 / Episodio 1",
      "palette": "Live-action realistic urban gangster revenge drama for a South American vertical-screen audience, serious. Preferred: trap, orchestral film score. Genres: trap, dark trap, orchestral film score. Electric guitar, nylon-string guitar, piano, cello, violin, strings, low synth; dry close-mic near-field production, melodies kept in the mid-high register for phone speakers.",
      "cues": [
        {
          "name": "M01_威势亮相",
          "from": "△暴雨。探照灯的光柱扫过灰色高墙。",
          "to": "△迭戈看了一眼那部手机，抬手，把那部手机推回卡洛斯怀里。",
          "duration": 23,
          "level": 2,
          "pov": "迭戈（主角）",
          "pov_evidence": "△迭戈看了一眼那部手机，抬手，把那部手机推回卡洛斯怀里。",
          "basis": "0 揭示；开场，十三年后出狱，几十人雨中脱帽低头迎老大，是威势亮相；脱帽低头的众兄弟是放大器，归迭戈；描写长、停顿多取下三分之一 BPM；主峰前一条，quiet, no drums。偏好：主角 × 揭示 × level 2 → orchestral film score",
          "prompt": "TrackType: Music. Cello melody, orchestral film score, solemn, no vocals, 76 BPM, A minor, no key change. Solo cello carries a clear legato melody in its high register, rising slowly; low strings answer the gaps with sustained notes, pulsing piano eighth notes keep a slow pulse. Soft, quiet, no drums. Close-mic strings, dry room. For a feared boss freed after thirteen years, his men still bowing."
        },
        {
          "name": "M02_散尽寻女",
          "from": "迭戈（Diego）：散了。",
          "to": "△卡点：迭戈走下台阶，一个人走进雨里。",
          "duration": 23,
          "level": 6,
          "pov": "迭戈（主角）",
          "pov_evidence": "迭戈（Diego）（平静）：车，各回各家。人，各回各家。从今天起，银锚会，没有叫迭戈的老大。",
          "basis": "3 决心；没换场，情绪反转：众人等老大回归，迭戈却当场解散银锚会、只说「去看我女儿」，一个人走进雨里，是下定决心；卡洛斯愣住、众人抬头是放大器；本集主峰；短句、连续动作取上三分之一 BPM；与 M01 换远关系调。偏好：主角 × 决心 × level 6 → trap",
          "prompt": "TrackType: Music. Electric guitar melody, trap, resolute, no vocals, 112 BPM, F minor, no key change. Electric guitar carries a clear rising anthemic melody in the upper register; nylon-string guitar answers each phrase, hard-hitting drums and 808s with crashing cymbals. Fortissimo, full band, hits full intensity within the first 4 bars. Punchy modern mix, tight 808s. For a man giving up his empire for the daughter he never met."
        }
      ]
    }
  ]
}
```

上面的例子是 v9.18 的输出。v9.19 起顶层多一个 `genre_works`，每集多一个 `references`，每条多一个 `pov_source`，写法见 `SKILL.md` 文末的例子。

| 字段 | 含义 | 下游用途 |
|---|---|---|
| `episodes` / `episode` | 每集一项，集名取剧本原文 | 按集拆分 |
| `genre_works[]` | 定本剧曲风的同题材作品，全剧一份，1–3 部：`work` 作品、`why` 题材和基调同在哪、`style` 配乐的曲风和整体声音（英文） | 人工复核曲风的出处；作品名不进提示词 |
| `references[]` | 参考作品，每场戏一条：`work` 作品、`scene` 哪场戏、情节和人物的处境与本集哪一条相同、`music` 那场戏的音乐、`borrow` 借的演奏效果、乐器和律动（英文，以演奏效果为主）、`for` 用在哪几条 | 人工复核曲风和乐器的出处；作品名不进提示词 |
| `palette` | 本剧偏好曲风（`Preferred`）、本集用到的曲风、乐器和录音空间，不进提示词 | 人工复核曲风 |
| `negative` | 只有 ElevenLabs 写，固定 `["lyrics"]`；SA3、Suno 不写 | ElevenLabs 拼进提示词末尾 `No lyrics.` |
| `model` | 只有 Suno 写，全剧顶层 `"suno"` | 选导出方式 |
| `style` / `generation_duration` / `hook` | Suno 的单条英文描述、生成用时长（max(16, duration)）、集尾钩子标记 | `suno.py requests` 导出请求 |
| `audios` / `videos` / `images` / `midis` | 只有 Suno 写，可选，四选一：该段的参考素材直链；写了就不写 `generation_duration` | 导出为参考生成请求，按 `duration` 裁切 |
| `name` | 编号 + 情绪 | 文件命名 |
| `from` / `to` | 这条覆盖的第一句、最后一句剧本原句 | 剪辑对到成片位置 |
| `duration` | 按剧本估的秒数 | 决定生成多长 |
| `level` | 强度 0–6，6 为主峰 | 剪辑定音量 |
| `bed` | 没鼓、慢慢铺的条才有，值为 `true` | 剪辑参考 |
| `pov` / `pov_source` / `pov_evidence` | 这一条的情绪归谁、停在第几档及原因、依据的剧本原句 | 人工复核 |
| `basis` | 切分依据、站在主角的位置读到的情绪、偏好推导（视角 × 情绪 × level → 曲风） | 人工复核 |
| `prompt` | Stable Audio 3 提示词，不超过 70 词；ElevenLabs 时换成 `styles`（6–10 个标签）+ `text`（110–200 词上下，按顺序写这一条的情绪怎么走、旋律、和声、律动、各件伴奏） | 调音乐模型；ElevenLabs 的请求是 `styles` 用逗号连起来，加 `text`，末尾加 `No lyrics.`，整条不超过官方的 4100 字符上限 |

## check.py 检查什么

| # | 规则 |
|---|---|
| 1 | 每集只有一个主峰（level 6），多集逐集检查 |
| 2 | `bed` 条 `level` 只能 0–2 |
| 3 | 每条 `prompt` 不超过 70 个英文词；ElevenLabs 的 `text` 在 110–260 个英文词之间（目标 110–200，略超不报错） |
| 4 | 每条有 `pov`、`pov_source`、`pov_evidence` |
| 5 | SA3 不写 `negative`，ElevenLabs 的 `negative` 只有 `lyrics`；条目不单独写；palette 有 `Preferred` |
| 6 | `basis` 开头是「判定表编号 戏剧作用」，BPM 在该戏剧作用的区间内，或 `basis` 写了「速度跟所借的戏」 |
| 7 | 相邻两条不同调；换近关系还是远关系调由模型按听感判断 |
| 8 | `pov` 写了类型（主角 / 配角 / 反派 / 被针对的人 / 双人 / 过去的自己） |
| 9 | 每条有偏好推导（`偏好：视角 × 情绪 × level → 曲风`） |
| 10 | `pov_source` 以「第 N 档」开头，档和 `pov` 的类型对得上（1：主角 / 双人 / 过去的自己，2：配角，3：被针对的人，4：反派） |
| 11 | `references` 至少 1 条，五项齐全，`borrow` 是英文、至少 4 个短语；每条音乐都被某一条的 `for` 覆盖；作品名没有出现在 `palette` 和提示词里；`genre_works` 有 1–3 部、三项齐全、`style` 是英文，作品名同样不进提示词 |
| 12 | Suno 计划：`duration` 1–45 整数，短于 10 秒只允许集尾且 `hook: true`；`generation_duration` 写了就等于 max(16, duration)；`style` 1–1000 字符，不写 `prompt`/`styles`/`text`/`negative`；参考素材只写一类，条数和后缀合规，写了参考就不写 `generation_duration`；`from`/`to` 非空；不查 BPM 和换调 |

另外，缺字段或 JSON 格式错误也会报错。切分对不对、情绪是不是主角此刻的心情、乐器选得好不好，由 AI 按 `SKILL.md` 判断，脚本不查；情绪另有一步 AI 复核，见「情绪复核」。参考作品是 AI 凭记忆找的，脚本和复核都不核实真假。
