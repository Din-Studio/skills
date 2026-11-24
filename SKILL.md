---
name: drama-bgm
description: |
  短剧生产流程中的 BGM 规划环节：输入一集剧本或分镜，按情绪切分音乐段、估算每段时长、排强度档，为每条写 AI 音乐模型提示词（Stable Audio 3 或 ElevenLabs），输出 plan.json。
  不负责：音效/拟音、生成音频文件、压制、对时、衔接与转场、音量调整、带歌词的歌曲。
---

# 短剧 BGM

输入只有剧本（或分镜）。所有判断只从剧本读，剧本没写的不编。

默认写 Stable Audio 3 的提示词（第 6 节）；输入里指定 ElevenLabs 时按第 7 节。

输出：只输出 plan.json 的 JSON 本身，不加代码围栏、不加说明。

按第 1–6 节的顺序做。底色、戏剧作用、潜台词、垫底/主导，每项都要能指出剧本依据。

## 1. 全集设定

**底色 `palette`**：先定基调，再按时代、地域、题材定可用的乐器范围和录音空间。

基调看剧本的写法：有夸张反转、搞笑道具或台词、宠物吐槽、打脸爽点的是**爽剧 / 喜剧**；以生死、仇恨、牺牲推动的是**严肃**。两类可以混在同一题材里（奇幻也可以是爽剧），基调决定音乐性格，题材只决定乐器色彩：

| 基调 | 音乐性格 |
|---|---|
| 爽剧 / 喜剧 | 受辱、被欺负写成带讽刺感的紧张（拨弦、木管跳音、低音单簧管、俏皮的小调），不写悲情；反击、打脸写成俏皮带劲的爽（明亮跳音弦乐、铜管短促重音、轻快打击，可以混现代节拍），不写皇家凯旋 |
| 严肃 | 按第 4 节的情绪直接写，悲就悲、燃就燃 |

基调写进 `tone`（`爽剧` 或 `严肃`）。`palette` 只是选乐器的范围，不拼进提示词；每条只写自己用到的乐器。`palette` 里不放打击乐，鼓和打击层在每条提示词里按 level 写。

| 剧本世界 | 底色 |
|---|---|
| 西式奇幻 / 中世纪 / 兽人部落 | 原声管弦 + 民谣乐器（锡口哨、竖琴、低音提琴），低沉的音乐厅混响 |
| 古装 / 仙侠 / 武侠 | 管弦 + 中国民乐（古筝、二胡、笛），空旷山谷混响 |
| 都市 / 豪门 / 职场 | 钢琴 + 弦乐 + 克制的现代节拍，干净近场 |
| 悬疑 / 犯罪 | 低音弦乐、低沉钢琴，偏干 |
| 科幻 / 机甲 | 管弦 + 合成器混合，宽声场 |

表里没有的题材，按最接近的一行推导。

## 2. 估时长

每条的 `duration` 是这条覆盖的剧本行时长之和，只用来决定生成多长的音乐：

| 剧本内容 | 时长 |
|---|---|
| 一行 ▲ 描写 | 2.5 秒 |
| 一句中文台词 | 字数 ÷ 4 秒，至少 1.5 秒 |
| 一句英文台词 | 词数 ÷ 2.5 秒，至少 1.5 秒 |
| 旁白、OS | 按台词计 |
| 字幕、人物介绍卡、场景标题 | 不计 |

## 3. 切分

**情绪主体**（每条配谁的情绪）：
- 优先跟剧本里写了反应的人走（表情、眼泪、发抖、愣住、在看这件事的人），不跟做这件事的人走。例：「地窖里尼诺的眼泪唰地下来」→ 父亲受刑这段配尼诺的恐惧，不配颚颌的凶狠。
- 没写反应时跟主角走。任何时候都不跟反派走。

**判定表**：只看情绪变没变，不看场景变没变。

| # | 情况 | 处理 |
|---|---|---|
| 0 | 全集第一条 | 开场 |
| 1 | 换场 + 情绪变了 | 换 |
| 2 | 换场 + 情绪没变 | 不换，跨场延续 |
| 3 | 没换场 + 情绪反转 | 换 |
| 4 | 没换场 + 情绪同向升级 | 不换，同一首逐步推到高潮 |
| 5 | 时间跳跃（闪回、想象） | 换 |

- 每条 10–45 秒，只有一种情绪；情绪转折靠换条。
- 不足 10 秒的段（短闪回、一闪而过的情绪）并进前一条，不单独起一条。
- 集尾钩子（新威胁出现、来电、反转）和前一条情绪不同时，单独起一条，不受 10 秒下限约束；它是集尾那条，写悬念结尾。
- 同一种情绪超过 45 秒：按判定表第 4 条拆成两条，后一条写成同一情绪的升级，换近关系调，两条按第 5 节差至少 2 档。
- 每条记起止的剧本原句：`from`（第一句）、`to`（最后一句）。

## 4. 每条的音乐设定

**戏剧作用**：从「紧张、揭示、推进、亲密、悲恸、回忆、释放、决心」里选一个，写进 `music.function`。这条的情绪词、BPM 区间都按它定。按情绪主体此刻的处境和潜台词判断，不按事件类型套：同样是追逐，主角被动逃命、孤立无援时是紧张或推进；主角主动出击、反击得手时是释放。

**情绪直给**：每条的情绪一听就懂，悲就悲、燃就燃，不含蓄、不反讽、不做反差配乐。

**潜台词**：配观众该感受到的，不配表面动作。
- 母亲撞刀保护儿子 → 母爱与牺牲：温柔、像摇篮曲的悲恸，不是恐怖。
- 主角被追杀 → 孤身无处可逃：急促但单薄的编制，不是英雄动作片。
- 反派得意 → 主角的屈辱或愤怒，不给胜利音乐。

**垫底 / 主导**：台词密集的条写成垫底（一件独奏或长音铺底、少打击、不写抢耳旋律）；台词少、靠动作推进的条写成主导。垫底只管编配，和第 5 节的 `bed` 不是一回事。

**乐器与音区**：

| 乐器族 | 情绪 | 适合 |
|---|---|---|
| 弦乐 | 温暖、悲伤、宏大、紧张 | 情绪铺底、长线紧张 |
| 木管（长笛、双簧管、锡口哨） | 纯真、自然、亲密 | 家园、童年、人物时刻 |
| 铜管 | 力量、英雄、威胁 | 高潮、反击、反派压迫 |
| 打击乐 | 能量、冲击、紧迫 | 动作、追逐、推进 |
| 钢琴 | 亲密、孤独、反思 | 独白、失去、回忆 |
| 合唱 | 神圣、规模、恐惧 | 史诗、超自然（纯器乐时慎用） |
| 电子 | 现代、疏离、科技 | 科幻、都市悬疑 |

低音区沉重压迫，中音区温暖日常，高音区脆弱、紧张或光亮。

**旋律放中高音区**：主奏走中高音区（锡口哨、小提琴、高把位大提琴、竖琴、钢琴中高音），低音只铺长音，不写律动型低音音型（如反复两个音的低音提琴）。手机外放放不出低频，低音区旋律也会和男声对白挤在一起。

**不重复**：每条音乐都要和本集其他条听起来不同，不写贯穿全集的固定动机或主题。相邻两条的主奏乐器、调、BPM 至少换两项；同一集里不出现主奏乐器、调、BPM 三项都相同的两条。

**BPM**：先按戏剧作用取区间，再看这一条的剧本写法：短句、连续动作、短促台词取区间上三分之一；长描写、长台词、停顿凝视取下三分之一；其余取中段。

| 戏剧作用 | BPM |
|---|---|
| 悲恸、亲密、回忆 | 60–80 |
| 紧张、揭示 | 70–100 |
| 决心、推进 | 85–120 |
| 释放 | 120–150 |

## 5. 强度档

每条标 `level`（0–6，6 = 主峰），表示这条音乐本身的编制和力度，决定第 6 节力度怎么写。没鼓、慢慢铺的条另标 `"bed": true`，`bed` 条的 level 只能是 0–2。四条硬规则：

1. 相邻两条至少差 2 档。
2. 主峰前一条至少比主峰低 4 档。
3. 每集必须有且只有一个主峰（level 6）。
4. `bed` 条的 `duration` 加起来不超过全集的一半。

排法：先定主峰（剧情最高点）为 6，前一条压到 0–2；主峰后一条 ≤ 4；其余条在 0–5 之间高低交替，保证相邻差 ≥ 2 档。垫底条 ≤ 4，level 5 留给台词少的条。

## 6. 提示词（Stable Audio 3）

英文，顺序固定：
```
TrackType: Music. <主奏乐器> melody, <曲风>, <一个情绪词>, no vocals, <BPM> BPM, <调式>, no key change. <主奏乐器 + 演奏法 + 音区 + 旋律走向>, <最多两件伴奏 + 节奏层>. <力度>. <制作质感>. <弧线>. For <一句潜台词>.
```
提示词自成一体，不拼接任何共用的段落，全条不超过 70 个英文词。主奏乐器写两次：开头一次，主奏句里一次。伴奏最多两件加一个节奏层，都从 `palette` 的范围里选。

SA3 只照顾最显著的几个词，冷门音色和轻声描述会被它换成默认的氛围钢琴或长音铺底：
- 主奏优先用 SA3 擅长的音色：钢琴、大提琴、小提琴、长笛、竖琴、单簧管、拨弦弦乐、弦乐组、铜管；不用 `muted violin`、`breathy clarinet` 这类加了特殊处理的说法。
- 每条都写 `clear melody`，包括轻的条和垫底条。不写 `leaving room for dialogue`、`ambient`、`drone` 作主体。

每条必须写到八项：

1. 情绪词，只一个，例如 `grieving`、`dread`、`resolute`、`tender`
2. 调性，一条内不转调：`A minor, no key change`、`D dorian, no key change`
3. 主奏，只一件，全程在：`solo cello carries the melody throughout`
4. 演奏法：`legato`、`spiccato`、`tremolo`、`muted`、`breathy`、`plucked`
5. 律动：`steady half-time pulse`、`driving eighth-note ostinato`
6. 编配关系：`low strings answer the gaps in the melody`
7. 制作质感，主奏的距离和处理加录音空间：`close-mic`、`with audible bow`、`warm concert hall reverb`
8. 排除项，放 `negative`：`choir, synthesizer, competing lead`。全局 `negative` 够用时条目不写；条目写了就整体覆盖全局，必须带上 `vocals`。

情绪：
- 靠乐器和编配表达，不堆形容词。悲伤：`solo cello`、`descending melodic lines`、`long pauses between phrases`；恐惧：`low drone`、`ostinato`、`no release`；紧迫：`spiccato strings`、`taiko`、`constant forward momentum`；坚定：`rising French horn theme`、`steady timpani pulse`。
- 不裸用 `epic`、`dark`、`cinematic`、`trailer`、`riser`、`impact`，要用就写清乐器、编制、质感（`low cello drone with muted horns`）。
- `For …` 写第 4 节的潜台词，不写动作：`For a mother's love as she sacrifices herself to save her son`。
- 不写音效、艺术家、乐队、影视原声名。

力度，和 `level` 一致：
- level 0–2：`soft`、`gentle`、一两件乐器，旋律仍清楚；不写 `pianissimo`、`sparse`；非 `bed` 条可以有轻打击（`soft frame drum`）。
- level 3–5：`mezzo-forte`，鼓或打击层从第一小节就在。
- 只有两种条写 `no drums`：`bed` 条，和主峰前那条（写 `quiet, no drums`）。
- 只有主峰条能写 `fortissimo`、`full orchestra`。
- 主峰条必须高昂，是这条情绪的顶点：写 `fortissimo`、满编制和爆发点（`hits full intensity within the first 4 bars`）；不写 `restrained`、`subtle`、`sparse`、`never peaks`；该条 `negative` 不放 `sudden changes`。编制服从情绪：
  - 燃、反击、释放：`full orchestra`、`soaring brass melody`、`thundering taiko and timpani`、`crashing cymbals`。
  - 悲恸、亲密：`full string section in unison`、`high strings an octave up`、`slow timpani rolls`、`a cymbal swell at the climax`，不用 taiko 和铜管主旋律。

调、弧线：
- 相邻两条换调，按两条情绪的关系判断：
  - 同一情绪升级、或情绪相近（紧张 → 推进、悲恸 → 回忆）：近关系调，即关系大小调或上下五度（A minor ↔ C major / D minor / E minor）。
  - 情绪方向反转（悲 ↔ 燃、恐惧 ↔ 决心、压迫 ↔ 释放）或时间跳跃：远关系调，即三度关系或同主音大小调互换（A minor ↔ C# minor / F minor / A major）。
  - 拿不准时按观众听感判断：想让人觉得「接着发展」用近关系，想让人觉得「变天了」用远关系。
- 判定表第 4 条（同向升级）的条写弧线：`starts sparse, builds steadily`；只有这条是主峰时才写 `builds steadily to full orchestra`。同一条又是主峰前那条时，只写 `slowly tightening`，不写 build。
- 集尾那条有钩子时写 `ends unresolved on a suspended chord, left hanging`。

反例：
- `epic, beautiful, emotional, high quality`：全是评价词。
- `sad, melancholic, lonely`：同义情绪叠加。
- `heart-pounding chase with sword clashes`：写了音效。
- 一条里「先紧张后悲伤再燃」：一条多种情绪。
- 主峰条写 `restrained dynamics, never peaks`。

## 7. 提示词（ElevenLabs Music v2.5）

用 ElevenLabs 时，条目写 `styles`（数组，6–10 个标签）和 `text`，不写 `prompt`；全局和条目的 `negative` 都写成数组；不写 `palette` 字段，底色放进每条 `styles`。
- `styles` 管整体：曲风、情绪、BPM、调式、`instrumental`、主奏乐器、录音质感。`text` 写时间顺序（`Start with just … then bring in …`）、旋律走向、力度和潜台词（`For …`）。两者不重复。
- 乐器带性格：`breathy tin whistle`、`close-mic cello with audible bow`。
- 排除项可以多写，放 `negative`。
- 第 5、6 节的力度、主峰、换调、弧线规则同样适用。
- `music` 照写；`emotion`、`genre`、`lead`、`key`、`bpm` 原样放进 `styles`（BPM 写 `86 BPM`）。

## 8. 按反馈修改

输入里附带上一版 plan.json 和修改意见时，在上一版上改，不重新规划。一次只处理一条意见，只改该行列出的内容，其他不动；改了乐器、BPM、调就同步改 `music`。BPM 调整不超出该条戏剧作用的区间。

| 反馈 | 怎么改 |
|---|---|
| 不够悲 | 换独奏乐器（大提琴、钢琴），慢 5–10 BPM，`descending melodic lines`，打击只留 `slow timpani rolls` |
| 不够燃 / 高潮平 | 加 5–10 BPM 或加节奏层，再加满编制；确认是 level 6、前一条 ≤ 2 |
| 太满 / 抢台词 | 去掉一层，主奏改长音，按垫底重写 |
| 太俗 / 像预告片 | 删 `epic`、`cinematic`，换成具体乐器和质感 |
| 和剧不搭 | 重新推导 `palette` |
| 没起伏 | 按第 5 节重排 level，核对力度词 |

## 9. 输出前核对

不满足就改 plan，再核对一遍：

- 每条 `duration` 在 10–45 秒内（集尾钩子可短于 10 秒）、一个情绪词，`basis` 对得上判定表条目，有 `from` 和 `to`。
- 每条 `music` 字段写全；`emotion`、`genre`、`lead`、`key`、`bpm` 在提示词里原样出现，`arc` 和弧线写法对得上。
- 四条强度规则全部满足，`bed` 条 level ≤ 2。
- 力度和 `level` 一致，只有主峰条满编制、有爆发点，编制服从情绪；`no drums` 只出现在 `bed` 条和主峰前那条。
- 每条一件主奏、在中高音区、八项写全，没有裸用 `epic` / `dark` / `cinematic`。
- 不重复：相邻两条主奏、调、BPM 至少换两项；同集没有三项全同的两条。
- BPM 在戏剧作用对应的区间内；相邻两条换了调，远近和情绪关系对得上。

## plan.json

```json
{
  "tone": "严肃",
  "palette": "Acoustic orchestral instruments with folk colour: tin whistle, celtic harp, double bass, close-mic low strings, warm concert hall reverb, fantasy film underscore.",
  "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, sudden changes",
  "cues": [
    {"name": "M01_恐惧压迫", "from": "▲远处火把连成一条线", "to": "颚颌（举着那截断角）：地契。在哪？", "duration": 38, "level": 2, "bed": true, "basis": "0 开场；地窖里尼诺发抖", "music": {"function": "紧张", "emotion": "dread", "role": "垫底", "genre": "fantasy film underscore", "lead": "flute", "key": "A minor", "bpm": 78, "arc": "tighten"}, "prompt": "TrackType: Music. ..."},
    {"name": "M02_悲恸", "from": "▲麦克斯满脸是汗", "to": "▲尼诺抹了把眼泪把怀表和租约塞进怀里", "duration": 20, "level": 6, "basis": "3 梅拉撞刀，情绪反转", "music": {"function": "悲恸", "emotion": "grieving", "role": "主导", "genre": "orchestral drama score", "lead": "cello", "key": "C# minor", "bpm": 66, "arc": "steady"}, "negative": "vocals, choir, synthesizer", "prompt": "..."}
  ]
}
```
- `name`：编号 + 情绪（`M01_恐惧压迫`），改版不重新编号；在两条之间插入新条时用 `M02a_…`。
- `from` / `to`：这条覆盖的第一句和最后一句剧本原句，摘到能唯一定位即可。相邻两条首尾相接，不重叠、不留空。
- `duration`：按第 2 节估的秒数，取整。
- `basis`：判定表编号 + 理由。
- `music`：这条选定的音乐参数，供检索复用，必须和提示词一致：
  - `function`：戏剧作用，八选一（第 4 节）。
  - `emotion`：提示词里那一个情绪词，原样。
  - `role`：`垫底` 或 `主导`。
  - `genre`：提示词里的曲风短语，原样。
  - `lead`：主奏乐器，用提示词里的英文名，不带演奏法和音区（`cello`，不写 `solo cello`、`high cello`）。
  - `key`：调，写成 `D minor`、`A major`、`D dorian`。
  - `bpm`：整数。
  - `arc`：弧线，四选一：`steady`（平稳，提示词写 `holds steady`）、`build`（同向升级）、`tighten`（主峰前收紧）、`unresolved`（集尾悬念）。同时符合几种时按 `unresolved` > `tighten` > `build` 取一个，提示词里各自的写法照写。
- 条目里的 `negative` 覆盖全局 `negative`。
