---
name: drama-bgm
description: |
  拿到短剧剧本或分镜文本、要为一集规划 BGM 时使用：只读剧本，按情绪切分音乐段、估算每段时长、排响度档，为每条写 AI 音乐模型提示词（Stable Audio 3 或 ElevenLabs），输出 plan.json。
  用户常这么说：「给这集配 BGM」「按剧本切一下音乐」「这段该配什么音乐」「写几条 BGM 提示词」「这里该不该换音乐」「BGM 不好听 / 高潮太平，改一改」。
  不适用：音效/拟音、生成音频文件、把 BGM 压进视频或对齐镜头、带歌词的歌曲、单独做一首完整音乐作品。
---

# 短剧 BGM

输入只有剧本（或分镜）。所有判断只从剧本读，剧本没写的不编。

输出一份 plan.json（格式见文末），不输出其他内容。

按第 1–6 节的顺序做。底色、动机、戏剧作用、潜台词、垫底/主导，每项都要能指出剧本依据。

## 1. 全集设定

有本剧前几集的 plan.json 时，原样沿用其中的 `palette` 和 `motifs`。

**底色 `palette`**：由时代、地域、题材定整集的乐器组合和录音空间，每条共用。

| 剧本世界 | 底色 |
|---|---|
| 西式奇幻 / 中世纪 / 兽人部落 | 原声管弦 + 民谣乐器（锡口哨、竖琴、手鼓、低音提琴），暗色音乐厅混响 |
| 古装 / 仙侠 / 武侠 | 管弦 + 中国民乐（古筝、二胡、笛、大鼓），空旷山谷混响 |
| 都市 / 豪门 / 职场 | 钢琴 + 弦乐 + 克制的现代节拍，干净近场 |
| 悬疑 / 犯罪 | 低音弦乐、低沉钢琴、稀疏打击，偏干 |
| 科幻 / 机甲 | 管弦 + 合成器混合，宽声场 |

**动机 `motifs`**：
- 主角一个 4–8 音的简单动机，写明承载乐器和旋律走向，如 `simple five-note rising motif on tin whistle`。
- 反复出场的关键人物或关系可再加一个，一集最多用两个。
- 每条都要出现动机，只按情绪变处理：悲伤放慢、转小调、交给大提琴；燃时交给铜管、放大。

## 2. 估时长

按剧本顺序逐行累加，得到每行的大致开始秒：

| 剧本内容 | 时长 |
|---|---|
| 一行 ▲ 动作描写 | 2.5 秒；一行有三个以上连续动作时 3–4 秒 |
| 一句中文台词 | 字数 ÷ 4 秒，至少 1.5 秒 |
| 一句英文台词 | 词数 ÷ 2.5 秒，至少 1.5 秒 |
| 字幕、人物介绍卡 | 不计 |

## 3. 切分

**情绪主体**（每条配谁的情绪）：
- 跟剧本里写了反应的人走（表情、眼泪、发抖、愣住、在看这件事的人），不跟做这件事的人走。例：「地窖里尼诺的眼泪唰地下来」→ 父亲受刑这段配尼诺的恐惧，不配颚颌的凶狠。
- 跟主角走，不跟反派走。

**判定表**：只看情绪变没变，不看场景变没变。

| # | 情况 | 处理 |
|---|---|---|
| 1 | 换场 + 情绪变了 | 换 |
| 2 | 换场 + 情绪没变 | 不换，跨场延续 |
| 3 | 没换场 + 情绪反转 | 换 |
| 4 | 没换场 + 情绪同向升级 | 不换，同一首逐步推到高潮 |
| 5 | 时间跳跃（闪回、想象） | 换 |

- 每条 10–45 秒，只有一种情绪；情绪转折靠换条。不足 10 秒的尾巴并进前一条。
- 边界只落在剧本的某一句上，每条的起点记剧本原句（`from`）。
- **留白**：全集最关键的一刻（真相揭穿、角色死去、关键誓言）音乐停 2–5 秒，一集最多一处。写法：前一条 `end` 早于后一条 `start`，后一条的 `gap` 写那一刻的剧本原句。

## 4. 每条的音乐设定

**戏剧作用**：从「紧张、揭示、推进、亲密、悲恸、回忆、释放、决心」里选一个。

**潜台词**：配观众该感受到的，不配表面动作。
- 母亲撞刀保护儿子 → 母爱与牺牲：温柔、像摇篮曲的悲恸，不是恐怖。
- 主角被追杀 → 孤身无处可逃：急促但单薄的编制，不是英雄动作片。
- 反派得意 → 主角的屈辱或愤怒，不给胜利音乐。

**垫底 / 主导**：台词密集的条写成垫底（一件独奏或长音铺底、低音区、少打击、不写抢耳旋律）；台词少、靠动作推进的条写成主导。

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

**BPM**：先按情绪取区间，再看这一条的剧本写法：短句、连续动作、短促台词取区间上三分之一；长描写、长台词、停顿凝视取下三分之一；其余取中段。

| 情绪 | BPM |
|---|---|
| 悲恸、亲密、回忆 | 60–80 |
| 紧张、恐惧、揭示 | 70–100 |
| 决心、推进 | 85–115 |
| 追逐、打斗、释放 | 120–150 |

## 5. 响度档

每条标 `level`（0–6，6 = 主峰）；没鼓、慢慢铺的条另标 `"bed": true`。四条硬规则：

1. 相邻两条至少差 2 档。
2. 主峰前一条至少比主峰低 4 档。
3. 一集只有一个主峰（level 6）；超过 90 秒的，每 90 秒最多一个。
4. `bed` 条加起来不超过有音乐总时长的一半。

排法：先定主峰（剧情最高点）为 6，前一条压到 ≤ 2，其余在 2–5 之间交替。垫底条一般 ≤ 3，level 5–6 留给台词少的条。

## 6. 提示词（Stable Audio 3）

英文，顺序固定：
```
TrackType: Music. <曲风>, <一个情绪词>, no vocals, <BPM> BPM, <调式>, no key change. <唯一主奏乐器 + 演奏法 + 音区 + 动机>, <伴奏 + 节奏层与律动>. <力度>. <制作质感>. <弧线 / 结尾形态>. For <一句潜台词>.
```
`palette` 会拼到每条末尾，提示词里不重复写。

每条必须写到八项：

1. 情绪词，只一个：`grieving`、`dread`、`resolute`、`tender`
2. 调性，一条内不转调：`A minor, no key change`、`dissonant string clusters`
3. 主奏，只一件，全程在：`solo cello carries the melody throughout`
4. 演奏法：`legato`、`spiccato`、`tremolo`、`muted`、`breathy`、`plucked`
5. 律动：`steady half-time pulse`、`driving eighth-note ostinato`
6. 编配关系：`low strings answer the gaps in the melody`
7. 制作质感：`close-mic`、`large hall reverb`、`dry room`
8. 排除项，放 `negative`：`choir, synthesizer, competing lead`

情绪：
- 靠乐器和编配表达，不堆形容词。悲伤：`solo cello`、`no drums`、`long pauses between phrases`；恐惧：`low drone`、`ostinato`、`no release`；紧迫：`spiccato strings`、`taiko`、`constant forward momentum`；坚定：`rising French horn theme`、`steady timpani pulse`。
- 不裸用 `epic`、`dark`、`cinematic`、`trailer`、`riser`、`impact`，要用就写清乐器、编制、质感（`low cello drone with muted horns`）。
- `For …` 写第 4 节的潜台词，不写动作：`For a mother's love as she sacrifices herself to save her son`。
- 不写音效、艺术家、乐队、影视原声名。

力度，和 `level` 一致：
- level 0–2：`pianissimo`、`sparse`、一两件乐器；主峰前那条写 `held back, quiet, no drums`。
- level 3–5：`mezzo-forte`，鼓从第一小节就在。
- `bed: true` 的条写 `no drums`，其他条不写。
- 只有主峰条能写 `fortissimo`、`full orchestra`。
- 主峰条必须高昂：写满编制（`full orchestra`、`soaring brass melody`、`thundering taiko and timpani`、`crashing cymbals`、`high strings an octave up`）和爆发点（`hits full intensity within the first 4 bars`）；不写 `restrained`、`subtle`、`sparse`、`never peaks`；该条 `negative` 不放 `sudden changes`。

调、弧线、结尾：
- 相邻两条换调：情绪反差大用远关系调，反差小用近关系调。
- 判定表第 4 条（同向升级）的条写弧线：`starts sparse, builds steadily to full orchestra`。
- 结尾形态只写在留白前那条和集尾那条：收束写 `ends on a resolved final chord with a natural decay`，悬念写 `ends unresolved on a suspended chord, left hanging`。集尾有钩子时，最后一条写悬念。

反例：
- `epic, beautiful, emotional, high quality`：全是评价词。
- `sad, melancholic, lonely`：同义情绪叠加。
- `heart-pounding chase with sword clashes`：写了音效。
- 一条里「先紧张后悲伤再燃」：一条多种情绪。
- 主峰条写 `restrained dynamics, never peaks`。

## 7. 提示词（ElevenLabs Music v2.5）

用 ElevenLabs 时，条目写 `styles`（数组，6–10 个标签）和 `text`，不写 `prompt`；全局 `negative` 写成数组；不写 `palette`，底色放进每条 `styles`。
- `styles` 管整体：曲风、情绪、BPM、调式、`instrumental`、主奏乐器、录音质感。`text` 只讲时间顺序：`Start with just … then bring in …`。两者不重复。
- 乐器带性格：`breathy tin whistle`、`close-mic cello with audible bow`。
- 排除项可以多写，放 `negative`。
- 第 5、6 节的力度、主峰、换调、结尾形态规则同样适用。

## 8. 按反馈修改

一次只改一个维度：

| 反馈 | 怎么改 |
|---|---|
| 不够悲 | 换独奏乐器（大提琴、钢琴），慢 5–10 BPM，`descending melodic lines`，去鼓 |
| 不够燃 / 高潮平 | 加 5–10 BPM 或加节奏层，再加满编制；确认是 level 6、前一条 ≤ 2 |
| 太满 / 抢台词 | 去掉一层，主奏改长音或低音区，按垫底重写 |
| 太俗 / 像预告片 | 删 `epic`、`cinematic`，换成具体乐器和质感 |
| 和剧不搭 | 重新推导 `palette` |
| 像好几首歌 | 每条带上 palette 和动机 |
| 没起伏 | 按第 5 节重排 level，核对力度词 |

## 9. 输出前核对

不满足就改 plan，再核对一遍：

- 每条 `end` − `start` 在 10–45 秒内、一个情绪词，`basis` 对得上判定表条目，有 `from`。
- 四条响度规则全部满足；留白最多一处、2–5 秒。
- 力度和 `level` 一致，只有主峰条满编制、有爆发点。
- 每条一件主奏、八项写全、带动机，没有裸用 `epic` / `dark` / `cinematic`。
- BPM 在情绪区间内；`palette`、`motifs` 与本剧前几集一致。

## plan.json

```json
{
  "palette": "Acoustic orchestral instruments with folk colour: tin whistle, celtic harp, frame drum, close-mic low strings, warm concert hall reverb, fantasy film underscore.",
  "motifs": {"尼诺": "simple five-note rising motif on tin whistle", "母子": "gentle three-note lullaby figure on celtic harp"},
  "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, sudden changes",
  "cues": [
    {"name": "M01_恐惧压迫", "from": "▲远处火把连成一条线", "start": 0, "end": 40, "level": 2, "bed": true, "basis": "4 同向升级", "prompt": "TrackType: Music. ..."},
    {"name": "M02_悲恸", "from": "▲梅拉倒地前，眼睛一直盯着地窖", "gap": "梅拉突然撞向小队长的刀尖", "start": 43, "end": 61, "level": 6, "basis": "3 梅拉撞刀，情绪反转", "negative": "vocals, choir, synthesizer", "prompt": "..."}
  ]
}
```
- `name`：编号 + 情绪（`M01_恐惧压迫`），改版不重新编号。
- `from`：起点的剧本原句，摘到能唯一定位即可。
- `gap`：留白那一刻的剧本原句，只在留白后那条写。
- `start` / `end`：按第 2 节估的秒数。相邻条 `end` = 下一条 `start`，只有留白处不相等；最后一条 `end` = 全集估算总时长。
- `basis`：判定表编号 + 理由。
- 条目里的 `negative` 覆盖全局 `negative`。
