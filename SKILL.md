---
name: drama-bgm
description: |
  只读剧本，给短剧配 BGM：从剧本推导该用什么音乐（世界观底色、主角动机、每条的戏剧作用和潜台词），按情绪切分音乐段并从剧本估算时长，写 AI 音乐模型提示词（Stable Audio 3 或 ElevenLabs），产出 plan.json。不看画面；生成和硬压进视频由下游执行（镜头衔接交给剪辑）。
  用户常这么说：「给这集配 BGM」「按剧本切一下音乐」「这段该配什么音乐」「写几条 BGM 提示词」「把 BGM 压进视频」「这里该不该换音乐」「BGM 不好听 / 高潮太平 / 听不到，改一改」。
  不适用：音效/拟音（Seedance 出视频时已自带）、带歌词的歌曲、单独做一首完整音乐作品。
---

# 短剧 BGM：读剧本、切分、提示词

本 skill 给文本模型用：所有信息（剧情、情绪、节奏、时长）都从剧本读，没有画面可看。

## 输入与产出

输入：
- **剧本或分镜**（必须，唯一信息来源）：推导音乐方向、情绪主体、情绪变化、节奏和时长。剧本里没写的不许编。
- 本剧前几集的 plan.json（有就给）：复用 `palette` 和 `motifs`。

产出：
1. **音乐方向**：世界观底色（palette）、主角动机、每条的戏剧作用、潜台词、垫底还是主导，每一项都写出剧本依据。
2. **切分表**：每条 BGM 的起点锚句（剧本原文）、估算起止秒、情绪主体、唯一情绪、戏剧作用、潜台词、响度档 level、是否铺垫、判定依据（对应判定表第几条）。
3. **plan.json**：切分表 + 每条提示词，格式见「plan.json」。

完成标准：每条估算 10–45 秒且只有一种情绪；每次换曲都能指出对应的判定条目和剧本锚句；每条的乐器选择和 BPM 都能追溯到剧本里的某个事实；4.5 的四条响度规则和留白规则逐条满足（能执行脚本时用 `check.py plan.json` 验证）。

## 步骤

### 1. 读剧本，定音乐方向

配乐是叙事工具，不是装饰：它要告诉观众画面没说出来的东西。先回答下面五个问题，每个答案都要能指出剧本里的依据。

**① 世界观 → 声音底色（palette）。** 从时代、地域、题材推导整集固定的乐器组合和录音空间，写进 plan 的 `palette`，每条共用：

| 剧本世界 | 底色方向（举例） |
|---|---|
| 西式奇幻 / 中世纪 / 兽人部落 | 原声管弦 + 民谣乐器（锡口哨、竖琴、手鼓、低音提琴），暗色音乐厅混响 |
| 古装 / 仙侠 / 武侠 | 管弦 + 中国民乐（古筝、二胡、笛、大鼓），空旷山谷混响 |
| 都市 / 豪门 / 职场 | 钢琴 + 弦乐 + 克制的现代节拍，干净近场 |
| 悬疑 / 犯罪 | 低音弦乐、低沉钢琴、稀疏打击，偏干 |
| 科幻 / 机甲 | 管弦 + 合成器混合，宽声场 |

**② 主题和动机（整部剧共用）。** 给主角定一个 4–8 音的简单主题，写清承载乐器和旋律走向（如 `a simple five-note rising motif on tin whistle`）。之后每条都让同一件乐器或同一个动机出现，只按情绪变换处理：悲伤时放慢、换小调、交给大提琴；燃时交给铜管、放大。这样整集听起来是一部片子，不是四首歌。
- 反复出场的关键人物或关系（母子、宿敌、搭档）可以各有一个动机，写进 plan 的 `motifs`，该人物或关系是这条的情绪主体时，用它代替主角动机。一集最多用两个动机，多了观众记不住。
- 主题和动机是整部剧的，不是一集的：第一集定下后，后面每集的 plan 原样复制 `palette` 和 `motifs`，不重新编。

**③ 每条的戏剧作用。** 从「紧张、揭示、推进、亲密、悲恸、回忆、释放、决心」里选一个，作为这条的功能。

**④ 潜台词。** 配观众该感受到的，不配画面上的动作。画面已经说了表层情绪时，音乐给下一层：
- 母亲撞刀保护儿子：表层是死亡，潜台词是「母爱和牺牲」→ 温柔、像摇篮曲的悲恸，不是恐怖。
- 主角被追杀：表层是逃跑，潜台词是「孤身一人、无处可逃」→ 急促但单薄的编制，不是英雄动作片。
- 反派得意：潜台词是主角的屈辱或愤怒，不给胜利音乐。

乐器族的情绪联想，用来把 ③④ 翻译成乐器：

| 乐器族 | 联想 | 适合 |
|---|---|---|
| 弦乐 | 温暖、悲伤、宏大、紧张 | 情绪铺底、长线紧张 |
| 木管（长笛、双簧管、锡口哨） | 纯真、自然、亲密 | 家园、童年、人物时刻 |
| 铜管 | 力量、英雄、威胁 | 高潮、反击、反派压迫 |
| 打击乐 | 能量、冲击、紧迫 | 动作、追逐、推进 |
| 钢琴 | 亲密、孤独、反思 | 独白、失去、回忆 |
| 合唱 | 神圣、规模、恐惧 | 史诗、超自然（纯器乐需求下慎用） |
| 电子 | 现代、疏离、科技 | 科幻、都市悬疑 |

音区同样带情绪：低音区 = 沉重、黑暗、压迫；中音区 = 温暖、日常；高音区 = 脆弱、紧张或光亮。同一件乐器，换音区就换情绪（大提琴低音区是压迫，高把位是哭腔）。

**⑤ 这条底下对白多不多。** 剧本里这段台词密集时，这条按「垫底」写：一件独奏乐器或长音铺底、低音区、少打击、不写抢耳的旋律；台词少、靠动作描写推进时按「主导」写，旋律和编制都可以放开。这是在编配上让位，不是压制时压低音量。

### 2. 从剧本估时间线

按剧本顺序逐行累加时长，得到每一行的大致开始秒：

| 剧本内容 | 估算时长 |
|---|---|
| 一行 ▲ 动作描写 | 2.5 秒；一行里写了三个以上连续动作的，3–4 秒 |
| 一句中文台词 | 字数 ÷ 4 秒，至少 1.5 秒 |
| 一句英文台词 | 词数 ÷ 2.5 秒，至少 1.5 秒 |
| 字幕、人物介绍卡（如【尼诺】） | 不另计 |

依据：牧场测试集梅拉撞刀之前有 9 行动作、8 句台词（约 84 字），按此估 43.5 秒，实际 39.6 秒。这只是估算，误差 ±20% 正常。所以每条的边界以**锚句**为准：记下这条从剧本哪一句开始（原文摘几个字），下游拿到成片后按锚句对到真实秒数，再改 `start` / `end`。

**BPM：情绪定区间，剧本节奏定区间内取高取低。**

| 情绪 | BPM 区间 |
|---|---|
| 悲恸、亲密、回忆 | 60–80 |
| 紧张、恐惧、揭示 | 70–100 |
| 决心、推进 | 85–115 |
| 追逐、打斗、释放 | 120–150 |

剧本节奏看这一条范围内的写法：短句、连续动作、打斗追逐、台词短促（「走。」「快！」），取区间上三分之一；长描写、长台词、停顿和凝视（「他捂住嘴，浑身发抖」），取下三分之一；其间取中段。区间只由情绪定，节奏只决定取高取低。

### 3. 定情绪主体

- 跟**剧本里写了反应的人**走（写了表情、眼泪、发抖、愣住、在看这件事的人）。观众代入的是「看到这件事的人」，不是「做这件事的人」。
  例：女主躲在角落看到偷情 → 配女主的震惊悲伤，不配情欲；「地窖里尼诺的眼泪唰地下来」→ 父亲受刑这段配尼诺的恐惧，不配颚颌的凶狠。
- 跟**主角**走，不跟反派走。反派得意时不给胜利音乐。

### 4. 切分：换 / 不换

判定依据是**情绪变没变**，不是场景变没变。一段音乐只承担一个剧情功能。

| # | 情况 | 处理 |
|---|---|---|
| 1 | 换场 + 情绪变了 | 必须换 |
| 2 | 换场 + 情绪没变 | 不换，音乐跨场延续 |
| 3 | 没换场 + 情绪反转 | 换 |
| 4 | 没换场 + 情绪同向升级（更紧张/更甜） | 不换，同一首写成逐步推到高潮 |
| 5 | 时间跳跃（闪回、想象） | 换，让观众一秒听懂「这是过去」 |

长度：每条 10–45 秒。不足 10 秒的情绪尾巴（如集尾 3 秒钩子）并进前一条，不单独起一条。

不负责衔接镜头：边界只落到剧本的某一句上，精确入点、交叉过渡交给剪辑。

**留白：一集最重要的那一句台词或那一个瞬间，音乐停掉。** 观众在突然的安静里最专注，音乐一直铺满反而削弱它。
- 一集最多留一处，长度 2–5 秒。选剧本里信息量或情绪冲击最大的一刻（真相揭穿、角色死去、关键誓言），不是每句重要台词都留。
- 做法是在切分表里让前一条的 `end` 早于后一条的 `start`，中间空着，并在 `gap` 里写留白对应的剧本原句；不在提示词里叫模型「停一下」，模型做不到准确的静音。
- 留白不算新的一条，不占 10–45 秒的长度要求；但空档前后两条仍按相邻条目查响度档差。

**集尾悬念：** 剧本在集尾抛出钩子（来电、反转、新威胁出现）时，最后一条的提示词结尾写成悬而不决（见步骤 5「结尾形态」），给下一集留口子；不单独生成一条 sting。

### 4.5 排响度档（整集起伏）

每条标 `level`（0–6，**1 档 = 2 LU**，6 = 主峰），压制时 level 6 = -16 LUFS（和对白齐平），每降一档 -2 LU：5=-18、4=-20、3=-22、2=-24、1=-26、0=-28。没鼓、慢慢铺的条目再标 `"bed": true`。

四条硬规则，`check.py` 会逐条查：

| # | 规则 | 为什么 |
|---|---|---|
| 1 | **相邻两条至少差 2 档（4 LU）** | 只差一档观众听不出来，等于没换 |
| 2 | **主峰前一条至少低 4 档（8 LU）** | 爆发前先憋一下，没有低就没有高 |
| 3 | **一集只炸一次**：60–90 秒只有一个 level 6，更长的每 90 秒最多一个 | 每次都一样响，就没有最响的地方 |
| 4 | **铺垫（`bed`）加起来不超过有音乐总时长的一半** | 铺垫太多整集都在憋，放不出来 |

排法：先定主峰（剧情最高点那条 = 6），再把它前一条压到 ≤ 2，其余条在 2–5 之间交替，保证相邻差 ≥ 2 档。情绪本来就轻的（悲恸、回忆）放低档，恰好可以当主峰前的「憋」。

和对白的关系（参考常规混音：音乐垫在对白下比对白低 8–12 dB，没有对白时只低 2–4 dB）：步骤 1 ⑤ 判为「垫底」的条（台词密集）一般排 level ≤ 3；level 5–6 留给台词少、靠音乐推情绪的条。这只是排档时的偏好，不在对白处做自动压低。

### 5. 写提示词

结构（顺序固定，英文写）：
```
TrackType: Music. <曲风>, <一个情绪词>, no vocals, <BPM> BPM, <调式>, no key change. <唯一主奏乐器 + 演奏法 + 音区（含主角动机）>, <伴奏 + 节奏层与律动>. <制作质感>. <弧线约束>. For <一句潜台词场景>.
```
plan 里的 `palette` 会自动拼到每条末尾，保证整集同一个乐团、同一个空间。

写之前把下面八项都想清楚，没写到的项模型会用最平庸的默认值填：

| 维度 | 要定的事 | 例 |
|---|---|---|
| 情绪温度 | 一个具体的情绪词 | `grieving`、`dread`、`resolute`、`tender` |
| 调性语言 | 大/小调、调式、协和或不协和；一条之内不转调 | `A minor, no key change`、`dissonant string clusters` |
| 主奏 | 只有一件乐器拿旋律，并且全程都在 | `solo cello carries the melody throughout` |
| 演奏法 | 怎么拉、怎么吹、怎么弹 | `legato`、`spiccato`、`tremolo`、`muted`、`breathy`、`plucked` |
| 律动 | 速度感、鼓的性格、密度 | `steady half-time pulse`、`driving eighth-note ostinato` |
| 编配关系 | 伴奏给主奏让出空间 | `low strings answer the gaps in the melody` |
| 制作质感 | 录音空间和距离 | `close-mic`、`large hall reverb`、`dry room` |
| 排除项 | 最可能跑偏的默认值 | `no choir, no synthesizer, no competing lead` |

规则：
- **一条一个情绪词。** 情绪靠乐器和编配表达，不靠堆形容词：
  - 悲伤：`solo cello`、`no drums`、`long pauses between phrases`、`never fully opens`
  - 恐惧/压迫：`low drone`、`ostinato`、`relentless`、`no release`
  - 紧迫：`spiccato strings`、`taiko`、`constant forward momentum`
  - 坚定：`rising French horn theme`、`steady timpani pulse`
- **主角动机写进主奏乐器那一句**，见步骤 1 ②。
- **只有一件主奏。** 想要哪件乐器被听见，就写成唯一主奏并要求全程都在（`throughout`、`remains audible when the drums enter`），同时在 `negative` 里排除抢戏的替代乐器。两件主奏会互相抢，模型最后往往两件都不突出。
- **小心会触发「通用预告片配乐」的词。** `epic`、`dark`、`cinematic`、`trailer`、`riser`、`impact` 单独出现时，模型会默认生成预告片式的轰鸣。要用就加限定：写清是什么乐器、多大编制、什么质感，比如不写 `dark cinematic`，写 `low cello drone with muted horns`。
- **`For …` 一句写潜台词**，不写动作：`For a mother's love as she sacrifices herself to save her son`，而不是 `For a woman stabbed by a sword`。
- **必须写制作质感**：`close-mic cello`、`dry percussion`、`large dark hall reverb` 等。这一项最能把平庸和具体拉开。
- **判定表第 4 条（同向升级）** 要写弧线：`starts sparse, builds steadily to full orchestra`。
- **提示词里的力度要和 level 一致**，不然压制拉开了响度，音乐本身还是平的：
  - level 0–2：`pianissimo`、`sparse`、一两件乐器；作为主峰前的「憋」时写 `held back, quiet, no drums`；
  - level 3–5：`mezzo-forte`、有节奏层，鼓从第一小节就在（不是铺垫）；
  - `bed: true` 的条必须写 `no drums`，非铺垫条不写；
  - 整集只有主峰那条能写 `fortissimo`、`full orchestra`，其他条不能用这些词。
  - 实测（2026-11，牧场 v7 原始音频）：**ElevenLabs 会照力度词出不同响度**（憋的那条 -23.6、主峰 -14.1 LUFS，差约 9.5 LU）；**Stable Audio 3 不会**，它把每条输出都做到差不多响（憋的那条 -15.5，比恐惧那条还响）。所以 SA3 的响度起伏只能靠 `mix.py` 拉开，提示词里的力度词对它只影响编制疏密和听感，仍要写。
- **主峰（level 6）必须高昂，不能平：**
  - 写满编制和力度：`full orchestra`、`fortissimo`、`soaring brass melody`、`thundering taiko and timpani`、`crashing cymbals`、`high strings an octave up`；
  - 写清楚爆发点：`hits full intensity within the first 4 bars` 或 `big swell into a full-orchestra climax`；
  - 不写 `restrained`、`never peaks`、`subtle`、`sparse`；本条的 `negative` 也不放 `sudden changes`、`big drop`；
  - 一条仍只表达一种情绪，高潮是这种情绪的顶点，不是换情绪。
- **换调体现情绪转折**：相邻两条用不同的调。情绪反差大的用远关系调，反差小的用近关系调。
- **结尾形态**：只给后面是留白的那条和集尾那条写，放在弧线约束之后：
  - 段落收束、情绪落地：`ends on a resolved final chord with a natural decay`；
  - 集尾悬念：`ends unresolved on a suspended chord, left hanging`；
  - 其他条不写，结尾由压制时的 1 秒淡出处理，写了也会被剪掉。
- 排除项只写能被去掉的东西，统一放 `negative`。
- 不写艺术家、乐队、具体影视原声名，把想要的感觉翻译成乐器、调式、演奏法和录音质感。

反例：
- `epic, beautiful, emotional, high quality` —— 评价词，模型没有对应的声音，白占字数。
- `sad, melancholic, lonely` —— 同义情绪叠加，等于一个信号。
- `heart-pounding chase with sword clashes` —— 写了音效。音效视频里已经有了。
- 一条里写「先紧张后悲伤再燃」—— 情绪转折靠换条，不靠一条里转。
- `not boring, not generic` —— 无效排除。
- 主峰条写 `restrained dynamics, builds gradually but never peaks` —— 等于叫模型别爆发，成片会显得平。
- 奇幻牧场题材四条全是同一套暗黑管弦、没有任何民谣乐器 —— 底色没从剧本推导，听不出「家园」被毁。

### 6. 自检

- [ ] 音乐方向五项都写了剧本依据
- [ ] 切分表每一行都能对上判定表条目，并有剧本锚句
- [ ] 每条估算 10–45 秒、只有一个情绪词
- [ ] 相邻差 ≥ 2 档、主峰前 ≥ 4 档、只有一个主峰、铺垫 ≤ 一半、留白最多一处且 2–5 秒（能执行脚本时跑 `check.py plan.json`）
- [ ] 提示词力度和 level 一致；只有主峰条有满编制和爆发点
- [ ] 每条 BPM 落在情绪区间内，取高取低能指出剧本节奏依据；palette 和 motifs 与本剧前几集一致
- [ ] 留白最多一处、2–5 秒，选在全集最关键的那一刻；留白前那条和集尾那条写了结尾形态
- [ ] 每条只有一件主奏，八个维度都写到了，没有裸用 `epic` / `dark` / `cinematic`

### 7. 按反馈修改

一次只改一个维度，其他维度不动，这样才知道是哪一项起了作用。

| 反馈 | 改哪个维度 | 怎么改 |
|---|---|---|
| 不够悲 | 主奏、速度、旋律方向 | 换独奏乐器（大提琴、钢琴），慢 5–10 BPM，写 `descending melodic lines`，去掉鼓；不要再加悲伤形容词 |
| 不够燃 / 高潮平 | 律动、编制、强度档 | 先加 5–10 BPM 或加节奏层，再加满编制；确认它是 level 6，前一条压到 ≤ 2 |
| 太满 / 抢台词 | 编配密度 | 去掉一层，主奏改长音或低音区，按「垫底」重写 |
| 太俗 / 像预告片 | 措辞 | 删 `epic`、`cinematic` 这类词，换成具体乐器和质感 |
| 和剧不搭 | palette | 回到步骤 1 ① 重新推导底色 |
| 听着像好几首歌 | 统一性 | 检查 palette 和主角动机是否每条都带上 |
| 音量小 / 没起伏 | 压制 | 调 `--peak` 或 `level`，不用重新生成；跑 `check.py` |

## 下游执行（不是文本模型的任务）

文本模型交出 plan.json 就算完成。下面是有执行环境的程序或人拿到 plan 之后做的事，写在这里是为了让 plan 的格式和它们对得上。

### 生成

```bash
FAL_KEY=... python3 -I ~/.agents/skills/drama-bgm/scripts/gen_sa3.py plan.json <输出目录> [--only M03_追杀 ...]
```
每条按 `(end - start) × 1.2 + 2.5` 秒生成：时长是从剧本估的，多留 20% 给下游按真实秒数裁剪。单价 $0.0376/条，与时长无关。

- 条目名用固定编号加情绪：`M01_恐惧压迫`、`M02_悲恸`。改版时不重新编号，回看日志和反馈才对得上。
- 已有音频不会被覆盖，旧文件自动备份成 `M02_悲恸.r1.mp3`、`.r2.mp3`。想回到某一版，把备份改回原名即可。
- 每次生成都会追加到 `<输出目录>/generation-log.jsonl`，记录时间、模型、完整提示词、negative、时长、seed、费用、sha256。
- 人已经认可的条目不要因为相邻条目改了就重跑，用 `--only` 只重跑要改的那条。
- **主峰条生成两版挑一版**：主峰决定整集爽不爽，同一提示词出两版的差异很大。对主峰条再跑一次 `--only`，第一版会自动备份成 `.r1`，两版都听，留更高昂的那版（多花一条的钱）。

### 压制

先按锚句把 plan 里的 `start` / `end` 改成成片里的真实秒数，再压制：

```bash
python3 -I ~/.agents/skills/drama-bgm/scripts/mix.py in.mp4 plan.json <音频目录> out.mp4 [--peak -16]
python3 -I ~/.agents/skills/drama-bgm/scripts/check.py plan.json out.mp4.bgm.wav
```
硬压：每条放在自己的 `[start, end)`，只做响度和淡入 0.5 秒、淡出 1 秒，与原音轨混合（`normalize=0`，原声不变）。不对齐镜头、不做交叉过渡。视频流直接复制。

响度按 `level` 定，见 4.5。整体太响或太小只调 `--peak`，不改档差。`mix.py` 同时输出纯 BGM 轨 `out.mp4.bgm.wav`，`check.py` 用它实测每条响度（避开淡入淡出），相邻实测差不到 3 LU、或主峰前实测低不到 7 LU 都算不通过。它也查留白：条目重叠、留白超过一处、或留白不在 2–5 秒都算不通过。留白处 `mix.py` 自然是静音，不用特殊处理。

**自查三问**（把 `.bgm.wav` 单独拿出来听）：音乐轨是不是一条平线？主峰前有没有明显的「低」？铺垫加起来有没有超过一半？

## plan.json

```json
{
  "palette": "Acoustic orchestral instruments with folk colour: tin whistle, celtic harp, frame drum, close-mic low strings, warm concert hall reverb, fantasy film underscore.",
  "motifs": {"尼诺": "simple five-note rising motif on tin whistle", "母子": "gentle three-note lullaby figure on celtic harp"},
  "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, sudden changes",
  "cues": [
    {"name": "M01_恐惧压迫", "from": "▲远处火把连成一条线", "start": 0, "end": 40, "level": 2, "bed": true, "basis": "4 同向升级", "prompt": "TrackType: Music. ..."},
    {"name": "M02_悲恸", "from": "▲梅拉倒地前，眼睛一直盯着地窖", "gap": "梅拉突然撞向小队长的刀尖", "start": 43, "end": 61, "level": 6, "basis": "3 梅拉撞刀，情绪反转", "prompt": "..."},
    {"name": "M03_追杀", "start": 61, "end": 81, "level": 6, "basis": "3 下令追杀", "negative": "vocals, choir, synthesizer", "prompt": "..."}
  ]
}
```
`from` 是这条起点的剧本原句（摘到能唯一定位即可），`start` / `end` 是从剧本估的秒数，下游按 `from` 对到成片后改成真实值。`end` 一般等于下一条的 `start`，最后一条的 `end` 是全集估算总时长；只有留白处 `end` 早于下一条 `start`，并在后一条写 `gap`（留白对应的剧本原句，见步骤 4「留白」）。条目里的 `negative` 会覆盖全局 `negative`，主峰条用它去掉 `sudden changes`。`motifs` 只给人看、跨集复制，脚本不读，动机要写进各条 `prompt`。

## 常见错误

| 现象 | 原因 | 处理 |
|---|---|---|
| 成片后半段「没有 BGM」 | 拼接或截断时出错，不是模型问题 | 先单独听生成的原始音频，再查压制 |
| BGM 听不到 | 原片对白比 -16 LUFS 响很多 | 先测原片响度，把 `--peak` 调到和对白齐平 |
| 整集一样响，没起伏 | 相邻只差一档，或提示词力度和 level 不一致 | 按 4.5 重排，跑 `check.py` |
| 想按场景切 | 把场景变化当成换曲依据 | 回到判定表，只看情绪 |
| 反派高光配了燃曲 | 情绪主体选错 | 跟剧本里写了反应的主角 |
| 音乐和剧本世界不搭 | palette 没从剧本推导 | 回到步骤 1 ① |
| 风格跑成电子/科幻 | 没写乐器和制作质感 | 补主奏乐器和 `acoustic orchestral instruments only` |
| 每条都像不同的歌 | 各写各的编制和空间，没有主角动机 | 用 `palette` 统一，加主角动机 |
| `mix.py` 报音频不够长 | 生成时长小于播放区间 | 重新生成该条 |

## 换用 ElevenLabs Music v2.5（Vercel）

```bash
cd ~/.agents/skills/drama-bgm/scripts && npm install      # 首次
AI_GATEWAY_API_KEY=... node ~/.agents/skills/drama-bgm/scripts/gen_el.mjs plan.json <输出目录> [M03_追杀 ...]
```
备份、日志规则和 `gen_sa3.py` 一样；压制和 `check.py` 通用。ElevenLabs 的 plan 和 SA3 的不能混用：条目写 `styles`（数组）和 `text`，不写 `prompt`；全局 `negative` 是数组；没有 `palette`，底色写进每条 `styles`。

提示词写法（来源见「参考来源」）：

- **五个问题必须答完**：曲风、情绪、乐器、速度、制作年代/处理。没答的项模型按「最平均」填。
- **乐器要带性格，不只写名字**：`breathy tin whistle`、`close-mic cello with audible bow`，而不是 `whistle, cello`。
- **编配按时间顺序讲**：`start with just … then bring in …`。`just` 是关键字，不写它模型会把留白填满。
- **排除项在 ElevenLabs 是主要手段**，可以放心写 `No …`，和 Stable Audio 那边「排除项少写」不同。
- **默认带人声**：必须 `forceInstrumental: true`，提示词里也写 instrumental。
- **不要重复**：styles 和 text 不写同一件事。styles 管整体（曲风、情绪、BPM、调式、主奏乐器、录音质感），text 只讲时间顺序和留白。重复描述会挤掉信息、稀释重点。
- **提示词不是越长越好**：官方说短而有画面感的提示词更有创造力，长提示词换的是控制力。BGM 要可控，用中等长度。
- `styles` 6–10 个标签；脚本拼成 `<styles>. <text>. No <negative>.`。
- 不能写艺术家、乐队、影视原声名，会返回 `bad_prompt`。
- composition plan（分段正反向 styles、seed 复现）更准，但 **Vercel 不透传**（2026-11 实测 invalid elevenlabs provider options），要用得直连 ElevenLabs API。
- 按秒计费 $0.0025/秒，同样按 `(end - start) × 1.2 + 2.5` 秒生成。

## 模型选择（2026-11 实测）

| 模型 | 50 分钟一部剧（约 110 条） | 说明 |
|---|---|---|
| Stable Audio 3 Medium（fal） | 约 30 元 | 默认。时长精确可控，纯器乐 |
| ElevenLabs Music v2.5（Vercel） | 约 53 元 | 效果稳，贵一倍；会照力度词出不同响度 |

测过并淘汰：豆包音乐（不按提示词出曲）、MiniMax、Fun-Music、Lyria 2（贵）。

## 参考来源

- ElevenLabs 专用：[官方 best practices](https://elevenlabs.io/docs/overview/capabilities/music/best-practices)、[ai-prompting-guides/elevenlabs-audio](https://github.com/CalamitousFelicitousness/ai-prompting-guides/blob/main/docs/elevenlabs-audio.md)、[fcsouza/elevenlabs-sound-music](https://github.com/fcsouza/agent-skills/blob/main/skills/elevenlabs-sound-music/SKILL.md)
- 响度规则：剪辑组的四条动态规则（相邻差两档、主峰前憋、一集一个主峰、铺垫不过半）
- 提示词：[musegen/music-prompt-skill](https://github.com/musegen/music-prompt-skill)、[Stable Audio 3 提示词指南](https://stability.ai/guides/stable-audio-3-prompt-guide)、[ElevenLabs music skill](https://github.com/elevenlabs/skills/blob/main/music/SKILL.md)
- 从剧本推导配乐（戏剧作用、潜台词、动机、乐器情绪表）：[calesthio/music-supervision-scoring](https://github.com/calesthio/generative-media-skills/blob/main/skills/production/audio-craft/music-supervision-scoring/SKILL.md)、[Film and Media Scoring Composer](https://www.thepromptindex.com/skill/1428-film-scoring)、[thenpceo/cinematic-score-and-sfx-skill](https://github.com/thenpceo/cinematic-score-and-sfx-skill)
- 切分规则：剪辑组《BGM 规则》。
- 整部剧主题与关系动机、关键台词下留白、BPM 跟剪辑节奏、结尾形态、集尾悬念：[hojiahao/cinefoundry sound-design-and-music](https://github.com/hojiahao/cinefoundry)（含 micro-drama 部分）。
- 音乐与对白的相对电平、静音靠剪掉不靠让模型生成、主峰出两版挑、音乐在结尾落地：[thatjuan/video-production](https://github.com/thatjuan/agent-skills/blob/main/skills/creative/video-production/SKILL.md) 的 `references/sound.md`、`assembly.md`。
- 参考 skill 里未采用的：一条配乐内做情绪变化、按时间码分段写提示词、composition plan 分段（与「一条一种情绪」冲突）；卡帧硬同步、生成后时间拉伸对齐画面、对白处自动压低（sidechain / ducking，对白下压 -12 至 -18 LU）、音效与分轨交付、单独的 sting 音效（与「只生成、硬压，衔接交给剪辑」的分工冲突，音效由 Seedance 自带）；整片 video-to-music 一次生成（ElevenLabs、sonilo 都有，但无法按情绪分条、控制档差，暂不用）；版权清算和 cue sheet（AI 原创配乐暂不需要）。

## 版本

本 skill 目录是独立 git 仓库，每个版本打 tag，改动记录和每版对应的测试成片见 `CHANGELOG.md`。

```bash
cd ~/.agents/skills/drama-bgm
git log --oneline --decorate     # 看有哪些版本
git diff v5 v6 -- SKILL.md       # 对比两版规则
git checkout v5 -- .             # 整体回滚到 v5（再提交一次即可固定）
```
改 skill 后提交并打新 tag；测试成片和音频目录用 tag 名命名（如 `v8.0/`、`*_v8.0_*.mp4`）。
