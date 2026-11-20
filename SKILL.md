---
name: drama-bgm
description: |
  给短剧/剧集成片配 BGM：先从剧本推导该用什么音乐（世界观底色、主角动机、每条的戏剧作用和潜台词），再按情绪切分音乐段、写 AI 音乐模型提示词（Stable Audio 3 或 ElevenLabs），生成后硬压进视频（镜头衔接交给剪辑）。
  用户常这么说：「给这集配 BGM」「按剧本切一下音乐」「这段该配什么音乐」「写几条 BGM 提示词」「把 BGM 压进视频」「这里该不该换音乐」「BGM 不好听 / 高潮太平 / 听不到，改一改」。
  不适用：音效/拟音（Seedance 出视频时已自带）、带歌词的歌曲、单独做一首完整音乐作品。
---

# 短剧 BGM：读剧本、切分、提示词、压制

## 输入与产出

输入：
- **剧本或分镜**（必须）：推导音乐方向、判定情绪主体和情绪变化。不许只看画面猜剧情。
- **成片视频**（必须）：用来定每条 BGM 的起止秒。只有剧本时只能估，必须在产出里标「待按成片校准」。
- 音乐模型 key：Stable Audio 3 走 fal（`FAL_KEY`），ElevenLabs 走 Vercel AI Gateway。不许写进文件或输出。

产出：
1. **音乐方向**：世界观底色（palette）、主角动机、每条的戏剧作用、潜台词、垫底还是主导，每一项都写出剧本依据。
2. **切分表**：每条 BGM 的起止秒、情绪主体、唯一情绪、戏剧作用、潜台词、强度档、判定依据（对应判定表第几条）。
3. **plan.json**：切分表 + 每条提示词，格式见「plan.json」。
4. 每条 BGM 音频，和压好 BGM 的成片。

完成标准：每条 10–45 秒且只有一种情绪；每次换曲都能指出对应的判定条目；每条的乐器选择都能追溯到剧本里的某个事实；每条 BGM 音频文件都有声音（对音频文件本身跑 `volumedetect`，mean_volume 不低于 -35 dB；测成片会把对白算进去，不作数）。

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

**② 主角动机。** 给主角定一个 4–8 音的简单主题，写清承载乐器和旋律走向（如 `a simple five-note rising motif on tin whistle`）。之后每条都让同一件乐器或同一个动机出现，只按情绪变换处理：悲伤时放慢、换小调、交给大提琴；燃时交给铜管、放大。这样整集听起来是一部片子，不是四首歌。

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

**⑤ 这条底下对白多不多。** 剧本里这段台词密集时，这条按「垫底」写：一件独奏乐器或长音铺底、低音区、少打击、不写抢耳的旋律；台词少、靠画面推进时按「主导」写，旋律和编制都可以放开。这是在编配上让位，不是压制时压低音量。

### 2. 拿到时间线

```bash
# 每秒一帧的联络表，每行 10 秒，按位置读时间（本机 ffmpeg 没有 drawtext）
ffmpeg -i in.mp4 -vf "fps=1,scale=240:-1,tile=10x5" sheet_%d.jpg
# 镜头切点
ffmpeg -i in.mp4 -filter:v "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'
```
对照剧本找到情绪拐点在第几秒，秒级精度即可。

### 3. 定情绪主体

- 跟**有反应镜头的人**走（被给特写、在看这件事的人）。观众代入的是「看到这件事的人」，不是「做这件事的人」。
  例：女主躲在角落看到偷情 → 配女主的震惊悲伤，不配情欲。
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

不负责衔接镜头：起止秒按情绪变化的大致位置定，精确入点、交叉过渡交给剪辑。

**强度档 `intensity`**：每条标 `low` / `mid` / `high`，决定压制响度，整集要有起伏：
- `low`：悲恸、回忆、亲密、独白。
- `mid`：紧张、悬疑、决心。
- `high`：剧情高潮（反击、变身、对决、复仇爆发、全员推进、追杀顶点）。一集通常 1–2 条。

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
- **`high` 档必须高昂，不能平：**
  - 写满编制和力度：`full orchestra`、`fortissimo`、`soaring brass melody`、`thundering taiko and timpani`、`crashing cymbals`、`high strings an octave up`；
  - 写清楚爆发点：`hits full intensity within the first 4 bars` 或 `big swell into a full-orchestra climax`；
  - 不写 `restrained`、`never peaks`、`subtle`、`sparse`；本条的 `negative` 也不放 `sudden changes`、`big drop`；
  - 一条仍只表达一种情绪，高潮是这种情绪的顶点，不是换情绪。
- **换调体现情绪转折**：相邻两条用不同的调。情绪反差大的用远关系调，反差小的用近关系调。
- 排除项只写能被去掉的东西，统一放 `negative`。
- 不写艺术家、乐队、具体影视原声名，把想要的感觉翻译成乐器、调式、演奏法和录音质感。

反例：
- `epic, beautiful, emotional, high quality` —— 评价词，模型没有对应的声音，白占字数。
- `sad, melancholic, lonely` —— 同义情绪叠加，等于一个信号。
- `heart-pounding chase with sword clashes` —— 写了音效。音效视频里已经有了。
- 一条里写「先紧张后悲伤再燃」—— 情绪转折靠换条，不靠一条里转。
- `not boring, not generic` —— 无效排除。
- `high` 档写 `restrained dynamics, builds gradually but never peaks` —— 等于叫模型别爆发，成片会显得平。
- 奇幻牧场题材四条全是同一套暗黑管弦、没有任何民谣乐器 —— 底色没从剧本推导，听不出「家园」被毁。

### 6. 生成

```bash
FAL_KEY=... python3 -I ~/.agents/skills/drama-bgm/scripts/gen_sa3.py plan.json <输出目录> [--only M03_追杀 ...]
```
每条按 `end - start + 2.5` 秒生成，留一点余量。单价 $0.0376/条，与时长无关。

- 条目名用固定编号加情绪：`M01_恐惧压迫`、`M02_悲恸`。改版时不重新编号，回看日志和反馈才对得上。
- 已有音频不会被覆盖，旧文件自动备份成 `M02_悲恸.r1.mp3`、`.r2.mp3`。想回到某一版，把备份改回原名即可。
- 每次生成都会追加到 `<输出目录>/generation-log.jsonl`，记录时间、模型、完整提示词、negative、时长、seed、费用、sha256。
- 人已经认可的条目不要因为相邻条目改了就重跑，用 `--only` 只重跑要改的那条。

### 7. 压制

```bash
python3 -I ~/.agents/skills/drama-bgm/scripts/mix.py in.mp4 plan.json <音频目录> out.mp4 [--lufs -20]
```
硬压：每条放在自己的 `[start, end)`，只做响度和淡入 0.5 秒、淡出 1 秒，与原音轨混合（`normalize=0`，原声不变）。不对齐镜头、不做交叉过渡。视频流直接复制。

响度按 `intensity` 分档：`low` = 基准 -4、`mid` = 基准、`high` = 基准 +4。基准默认 -20 LUFS，即 -24 / -20 / -16。短剧对白一般在 -16 LUFS 左右，`high` 档和对白齐平，`low` 档在对白下方 8 LU。整体太响或太小只调 `--lufs`，不改档差。

### 8. 按反馈修改

一次只改一个维度，其他维度不动，这样才知道是哪一项起了作用。

| 反馈 | 改哪个维度 | 怎么改 |
|---|---|---|
| 不够悲 | 主奏、速度、旋律方向 | 换独奏乐器（大提琴、钢琴），慢 5–10 BPM，写 `descending melodic lines`，去掉鼓；不要再加悲伤形容词 |
| 不够燃 / 高潮平 | 律动、编制、强度档 | 先加 5–10 BPM 或加节奏层，再加满编制；`intensity` 改为 `high` |
| 太满 / 抢台词 | 编配密度 | 去掉一层，主奏改长音或低音区，按「垫底」重写 |
| 太俗 / 像预告片 | 措辞 | 删 `epic`、`cinematic` 这类词，换成具体乐器和质感 |
| 和剧不搭 | palette | 回到步骤 1 ① 重新推导底色 |
| 听着像好几首歌 | 统一性 | 检查 palette 和主角动机是否每条都带上 |
| 音量小 / 没起伏 | 压制 | 调 `--lufs` 或 `intensity`，不用重新生成 |

### 9. 自检

- [ ] 音乐方向五项都写了剧本依据
- [ ] 切分表每一行都能对上判定表条目
- [ ] 每条 10–45 秒、只有一个情绪词
- [ ] 每条都标了 `intensity`，整集有起伏；`high` 条的提示词有满编制和爆发点，没有压抑类措辞
- [ ] 每条只有一件主奏，八个维度都写到了，没有裸用 `epic` / `dark` / `cinematic`
- [ ] 对每条音频文件跑 `volumedetect` 确认有声音，再交给人听（AI 音频分析不可靠，以人耳为准）

## plan.json

```json
{
  "palette": "Acoustic orchestral instruments with folk colour: tin whistle, celtic harp, frame drum, close-mic low strings, warm concert hall reverb, fantasy film underscore.",
  "negative": "vocals, wordless vocals, choir, synthesizer, electronic drums, sudden changes",
  "cues": [
    {"name": "M01_恐惧压迫", "start": 0, "end": 40, "intensity": "mid", "basis": "4 同向升级", "prompt": "TrackType: Music. ..."},
    {"name": "M02_悲恸", "start": 40, "end": 61, "intensity": "low", "basis": "3 梅拉撞刀，情绪反转", "prompt": "..."},
    {"name": "M03_追杀", "start": 61, "end": 81, "intensity": "high", "basis": "3 下令追杀", "negative": "vocals, choir, synthesizer", "prompt": "..."}
  ]
}
```
`end` 等于下一条的 `start`，最后一条的 `end` 等于视频时长。条目里的 `negative` 会覆盖全局 `negative`，`high` 条用它去掉 `sudden changes`。

## 常见错误

| 现象 | 原因 | 处理 |
|---|---|---|
| 成片后半段「没有 BGM」 | 拼接或截断时出错，不是模型问题 | 先单独听生成的原始音频，再查压制 |
| BGM 听不到 | 基准响度比对白低太多 | 先测原片响度，BGM 基准在对白下方约 4 LU |
| 整集一样响，没起伏 | 没分 `intensity` 档 | 按步骤 4 分档 |
| 想按场景切 | 把场景变化当成换曲依据 | 回到判定表，只看情绪 |
| 反派高光配了燃曲 | 情绪主体选错 | 跟有反应镜头的主角 |
| 音乐和剧本世界不搭 | palette 没从剧本推导 | 回到步骤 1 ① |
| 风格跑成电子/科幻 | 没写乐器和制作质感 | 补主奏乐器和 `acoustic orchestral instruments only` |
| 每条都像不同的歌 | 各写各的编制和空间，没有主角动机 | 用 `palette` 统一，加主角动机 |
| `mix.py` 报音频不够长 | 生成时长小于播放区间 | 重新生成该条 |

## 换用 ElevenLabs Music v2.5（Vercel）

写法参照 ElevenLabs 官方 music skill 和 best practices：
- 每条在 plan 里写 `styles`（6–10 个标签，覆盖曲风、情绪、BPM、调式、主奏乐器、制作质感，以及 palette 的关键乐器）和 `text`（按时间顺序描述编配，用 `start with just … then bring in …` 标出留白，主角动机写在这里）。
- 提示词拼成：`<styles 逗号连接>. <text>. No <negative 逐项>.`，并带 `forceInstrumental: true`、`musicLengthMs`。
- 不能写艺术家或乐队名，会被拒。
- 官方的 composition plan（按段 positive/negative styles）比纯文本更准，但 **Vercel 网关不透传**（2026-11 实测报 invalid elevenlabs provider options）；要用就得直连 ElevenLabs API。
- 按秒计费 $0.0025/秒，同样按 `end - start + 2.5` 秒生成，压制仍用 `mix.py`，`intensity` 同样生效。

## 模型选择（2026-11 实测）

| 模型 | 50 分钟一部剧（约 110 条） | 说明 |
|---|---|---|
| Stable Audio 3 Medium（fal） | 约 30 元 | 默认。时长精确可控，纯器乐 |
| ElevenLabs Music v2.5（Vercel） | 约 53 元 | 效果稳，贵一倍 |
| 豆包音乐（火山） | 约 6 元 | 已淘汰：不按提示词出曲，偏电子 |

## 参考来源

- 提示词：[musegen/music-prompt-skill](https://github.com/musegen/music-prompt-skill)、[Stable Audio 3 提示词指南](https://stability.ai/guides/stable-audio-3-prompt-guide)、[ElevenLabs music skill](https://github.com/elevenlabs/skills/blob/main/music/SKILL.md)
- 从剧本推导配乐（戏剧作用、潜台词、动机、乐器情绪表）：[calesthio/music-supervision-scoring](https://github.com/calesthio/generative-media-skills/blob/main/skills/production/audio-craft/music-supervision-scoring/SKILL.md)、[Film and Media Scoring Composer](https://www.thepromptindex.com/skill/1428-film-scoring)、[thenpceo/cinematic-score-and-sfx-skill](https://github.com/thenpceo/cinematic-score-and-sfx-skill)
- 切分规则：剪辑组《BGM 规则》。
- 参考 skill 里未采用的：一条配乐内做情绪变化、按时间码分段写提示词（与「一条一种情绪」冲突）；卡帧硬同步、生成后时间拉伸对齐画面、对白处自动压低、音效与分轨交付（与「只生成、硬压，衔接交给剪辑」的分工冲突）；版权清算和 cue sheet（AI 原创配乐暂不需要）。

## 版本

本 skill 目录是独立 git 仓库，每个版本打 tag，与测试成片的版本号一致，改动记录见 `CHANGELOG.md`。

```bash
cd ~/.agents/skills/drama-bgm
git log --oneline --decorate     # 看有哪些版本
git diff v5 v6 -- SKILL.md       # 对比两版规则
git checkout v5 -- .             # 整体回滚到 v5（再提交一次即可固定）
```
改 skill 后提交并打新 tag；测试成片和音频目录用同一个版本号命名（如 `v6/`、`*_v6*.mp4`）。
