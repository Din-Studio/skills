---
name: drama-bgm
description: 短剧生产流程中的 BGM 规划环节。一次输入整部编剧稿（一集或多集），逐场判断情绪视角、情绪和浓度，按情绪切分音乐段、估算每段时长，为每条写 AI 音乐模型提示词（Stable Audio 3 或 ElevenLabs Music），一次输出全部集的 plan.json。在为短剧规划背景音乐、写音乐生成提示词时使用。不负责音效/拟音、生成音频文件、压制、对时、衔接与转场、音量调整、带歌词的歌曲。
metadata:
  version: "9.18"
---

# 短剧 BGM

输入是整部编剧稿（或分镜），可以是一集，也可以是多集，一次给全。所有判断只从剧本读，剧本没写的不编。多集时每集单独规划：palette、切分、主峰、强度规则都按集算，集与集之间不统一、不复用。

默认写 Stable Audio 3 的提示词（第 6 节）；输入里指定 ElevenLabs 时按第 7 节。

输出：一次输出全部集的 plan.json 的 JSON 本身，不加代码围栏、不加说明。输入里指定了集数时，只输出那几集，其余集只用来理解人物和前情。

每集按四步做，每一步都要能指出剧本依据：
1. 情绪视角：这一段的情绪属于谁（第 3 节）。
2. 情绪：这个人此刻是什么情绪，并按情绪切分（第 3、4 节）。
3. 浓度：这条音乐的强度档（第 5 节）。
4. 提示词（第 6、7 节）。

开始前先定全集底色（第 1 节），时长按第 2 节估。

输入可以附带项目定位：画风、上映地区、平台形态、目标受众、题材类型、偏好曲风。有定位时按第 1 节「本剧偏好曲风」推导；没有时只从剧本推导。

## 1. 全集设定

**底色 `palette`**：先定基调，再按下面的曲风规则定本集的曲风范围、可用乐器和录音空间。

**曲风**：古典、交响、流行、电子、摇滚、民谣、爵士都可以用，不预设，按下面的偏好框架推出哪种最贴。曲风写流媒体平台上真实存在的曲风标签（`orchestral film score`、`pop ballad`、`dark pop`、`reggaeton`、`Latin pop`、`pop rock`），不写自造的组合词（`modern fantasy pop`、`Latin urban score`）；SA3 认得真实标签，认不得组合词。

只用偏好正向引导模型，不做禁用：不列禁用曲风，也不写负面提示词（ElevenLabs 例外，见第 7 节）。想避开的风格，靠把想要的曲风、乐器、律动写具体来避开。

**本剧偏好曲风**（每部剧定一次）：输入给了就用；没给就推断 1–2 个，作为这部剧的声音身份。

偏好曲风和每条的变体都用大众曲风：目标地区普通观众叫得出名字、主流榜单上常见的大类，或大类加一个常见限定词（`pop`、`dance-pop`、`pop ballad`、`dark pop`、`hip-hop`、`trap`、`R&B`、`rock`、`pop rock`、`EDM`、`reggaeton`、`Latin pop`、`Latin trap`、`K-pop`、`orchestral film score`、`epic orchestral`）。不用小众的地区、年代、圈层子流派（`bolero`、`corrido tumbado`、`celtic folk`、`synthwave`、`noir jazz`、`drill`、`chiptune`），拿不准就退回上一级大类。大众曲风观众一听就认得出情绪，模型也通常出得更稳。地域色彩用乐器补（尼龙弦吉他、güira、古筝），不靠曲风名。

偏好曲风由题材和画风决定，上映地区只决定加哪些地域色彩乐器，不决定曲风。按下面顺序推，前面的优先：
1. 题材类型：复仇、黑帮、悬疑 → `trap`、`hip-hop`、`dark pop`、`orchestral film score`；甜宠、逆袭、喜剧 → `pop`、`dance-pop`；史诗、奇幻 → `orchestral film score`、`epic orchestral`、`orchestral pop`。
2. 项目定位：
   - 画风：动画（皮克斯、迪士尼）→ 旋律好记、音色明亮饱满的流行、管弦流行；真人写实 → 真实乐器质感、偏干的近场制作。
   - 目标受众：年轻、女性 → 旋律线清楚、律动轻快的流行；男性、动作向 → 重鼓、失真吉他、808。
   - 上映地区：只加地域色彩乐器，写进 `palette` 的乐器里，由各条按需选作主奏或点缀。南美、拉美 → 尼龙弦吉他、güira、bongos；中国 → 古筝、二胡、笛；日韩 → 对应的流行制作质感。
   - 竖屏短剧：手机外放，主奏放中高音区，不靠低频撑情绪。
3. 剧本世界，见下面的表。

**每条的偏好**：每条按「情绪 → 视角 → 强度」三步，从本剧偏好曲风推出这一条的曲风、主奏和律动，写进提示词。

第一步，情绪定曲风家族。先按第 4 节定这条的戏剧作用，查下表：情绪词从这一行选，BPM 取这一行的区间；曲风优先用本剧偏好曲风在这一行的变体，保住全剧的声音身份，偏好曲风在这一行没有贴切的变体时才用通用曲风。变体也写真实曲风标签。

| 戏剧作用 | 包括 | 情绪词 | BPM | 家族特征 | 变体（偏好 `dance-pop` / `trap` / `orchestral film score`） | 通用曲风 |
|---|---|---|---|---|---|---|
| 紧张 | 恐惧、威胁、被逼近、逃命 | `tense`、`dread`、`uneasy` | 70–100 | 小调、持续脉冲、留空间 | `dark pop` / `dark trap` / `suspense film score` | `dark pop` |
| 讽刺（只用于爽剧） | 受辱、被嘲笑、憋着劲 | `mischievous`、`wry`、`sly` | 85–110 | 跳音、拨弦、俏皮的小调律动 | `quirky pop` / `hip-hop` / `comedy film score` | `quirky pop` |
| 揭示 | 真相、身份、威势亮相、冷峻疏离 | `solemn`、`ominous`、`cold` | 70–100 | 慢、长音铺底、低音托底，旋律在中高音区缓缓展开，不靠脉冲 | `dark pop` / `dark trap` / `orchestral film score` | `orchestral film score` |
| 推进 | 行动、赶路、筹划、追查 | `driving`、`urgent`、`focused` | 85–120 | 稳拍、八分音符固定音型 | `pop rock` / `trap` / `orchestral film score` | `pop rock` |
| 决心 | 下定决心、愤怒转为行动、隐忍蓄力 | `resolute`、`determined`、`defiant` | 85–120 | 上行旋律、稳拍、逐步加层 | `pop rock` / `trap` / `orchestral film score` | `pop rock` |
| 释放 | 燃、反击、打脸、胜利 | `triumphant`、`exhilarated`、`fierce` | 120–150 | 满编制、强拍、明亮主旋律 | `dance-pop anthem` / `hard-hitting trap` / `epic orchestral` | `pop anthem` |
| 亲密 | 温情、甜、不舍、信任 | `tender`、`warm`、`hopeful` | 60–80 | 明亮、原声、轻律动 | `acoustic pop` / `R&B` / `orchestral pop` | `acoustic pop` |
| 悲恸 | 失去、死别、绝望 | `grieving`、`heartbroken`、`desolate` | 60–80 | 慢、下行长线旋律、句间留白 | `pop ballad` / `R&B ballad` / `orchestral film score` | `pop ballad` |
| 回忆 | 闪回、怀念 | `nostalgic`、`wistful` | 60–80 | 编制减半、更暖更旧的质感 | `pop ballad` / `R&B ballad` / `orchestral film score` | `piano ballad` |

表里没有的情绪归到最接近的一行，`basis` 写明归到哪一行：愤怒要行动时归决心，被压着发不出来时归紧张；冷漠、疏离归揭示。

第二步，视角定音色和角度，是谁的声音：

| 视角 | 偏好怎么调 |
|---|---|
| 主角 | 直接用第一步的变体；主奏用明亮、像人声的中高音乐器（钢琴、小提琴、合成 lead、电吉他、尼龙弦吉他） |
| 配角 | 同一家族的轻量、原声写法；主奏换和前后主角条不同的乐器族 |
| 反派（三项条件成立） | 同一家族的暗面：小调、低音合成器或低音弦乐托底、更慢更重的律动，情绪词可以用 `menacing`、`sardonic`、`bitter`，不受第一步那一行限制 |
| 被针对的人（反派施压，视角归他） | 紧张家族，写被逼近的脉冲，不写反派的得意 |
| 双人 | 两件旋律乐器一问一答（`call and response`），写两人之间的张力 |
| 过去的自己、回忆 | 同一家族的回忆写法：编制减半、更暖更旧的质感（`warm tape saturation`、`soft felt piano`） |

第三步，强度定编制：level 0–2 选一两件乐器就能成立的写法；3–5 有稳定律动；主峰用能撑满编制的写法（第 5、6 节）。

每条在 `basis` 末尾写一句推导：`偏好：<视角> × <情绪> × level <n> → <曲风>`，如 `偏好：主角 × 释放 × level 6 → dance-pop anthem`。

`palette` 第一句写依据的定位或剧本世界，第二句写 `Preferred: …`，第三句写本集用到的曲风（偏好曲风和它的变体），再写乐器和录音空间（如 `Pixar-style animated, North American young female audience. Preferred: dance-pop, orchestral pop. Genres: dance-pop anthem, quirky pop, dark pop. ...`）。

基调看剧本的写法：有夸张反转、搞笑道具或台词、宠物吐槽、打脸爽点的是**爽剧 / 喜剧**；以生死、仇恨、牺牲推动的是**严肃**。两类可以混在同一题材里（奇幻也可以是爽剧），基调决定音乐性格，题材只决定乐器色彩：

| 基调 | 音乐性格 |
|---|---|
| 爽剧 / 喜剧 | 受辱、被欺负按情绪家族表的「讽刺」写（拨弦、跳音、俏皮的小调律动），不写悲情；反击、打脸写成带劲的爽（流行 anthem、摇滚、trap 或管弦推进，明亮主旋律），不写皇家凯旋 |
| 严肃 | 按第 4 节的情绪直接写，悲就悲、燃就燃 |

它只是选乐器的范围，不拼进提示词；每条只写自己用到的乐器。`palette` 里不放打击乐，鼓和打击层在每条提示词里按 level 写。

| 剧本世界 | 常用曲风 |
|---|---|
| 西式奇幻 / 童话 | `orchestral film score`、`orchestral pop`；竖琴、钟琴（celesta）、弦乐、木管 |
| 古装 / 仙侠 / 武侠 | 国风、中国民族管弦；古筝、二胡、笛、大鼓 |
| 都市 / 豪门 / 职场 | `pop`、`R&B`、`neo-classical piano`；钢琴、电钢琴、弦乐、合成 bass |
| 悬疑 / 犯罪 | `dark pop`、`trap`、`suspense film score`；低音合成器、钢琴、吉他、低音弦乐 |
| 科幻 / 机甲 | `EDM`、`epic orchestral`；合成器、宽声场 |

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

## 3. 情绪视角与切分

**情绪视角**（每条配谁的情绪）按段判断，不按镜头判断：一条音乐覆盖 10–45 秒，中间切到别人一两行、不足 10 秒，视角不变。

先逐场列出在场人物和每个人在这场的处境，再对每段按顺序问，第一条成立就停：

1. 剧本明写了谁的主观视角：OS、内心独白、第一人称旁白、「从门缝里看见」「他盯着」这类从某人眼睛看出去的描写 → 这个人。
2. 这一段结束时谁的处境变化最大：失去、得到、被威胁、被羞辱、做出决定、得知真相 → 这个人。只算剧本写出来的变化。
3. 第 2 步有两人以上并列时，数这段里各人的反应描写（表情、眼泪、发抖、愣住、攥拳、沉默、看向某处）→ 反应最多的人。群像和路人的反应计到引发它的人头上。
4. 仍然并列，或两人互相牵动（对峙、诀别、告白、谈判）→ 双人视角。
5. 以上都判不出 → 主角。

判出来的人按类型取情绪：
- 主角：默认的视角。
- 配角（亲人、盟友、被保护的人）：主角不在场，或主角只在执行动作，损失和反应写在配角身上。
- 反派：只在三项同时成立时才是视角：剧本写了反派自己的内心（OS、回忆、犹豫、软肋），这段讲的是他自己的处境，主角不在场。反派在施压、得意、密谋时，处境被改变的是他针对的人，视角归那个人，即使那人不在场：配受威胁一方的不安或屈辱，不配反派的得意。
- 群像、路人：不单独作视角。全场哗然、众人沉默、围观起哄是放大器，情绪归引发它的人；没有引发者（灾难、集体恐慌）时归在场的主角一方。
- 双人：情绪写两人之间的张力（拉扯、不舍、对峙、试探），不写任何一方单独的情绪。
- 过去的自己（闪回、回忆）：按回忆里那个人当时的处境判断，判定表第 5 条照常换条。
- 只有环境描写、没有人物的段：跟接下来出场的人的视角；它在场尾时，跟前一段的视角。

反例：
- 跟做事的人走：颚颌掰断麦克斯的鹿角，配颚颌的凶狠。应按第 3 步数反应：「地窖里尼诺的眼泪唰地下来」→ 尼诺的恐惧。
- 跟镜头走：一段里切到路人尖叫一行，就把这段改成惊慌。路人是放大器，视角不变。
- 跟反派走：反派密谋除掉主角，配阴谋得逞的得意。应归被针对的主角：威胁逼近的不安。

视角每段只取一个，写进 `pov`，依据写进 `pov_evidence`。

**判定表**：只看情绪变没变，不看场景变没变。视角变了且持续 10 秒以上，算情绪变了。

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

**戏剧作用**：从第 1 节情绪家族表的九行里选一个（讽刺只用于爽剧），写在 `basis` 的判定表编号后面（`3 决心；…`）。这条的情绪词、BPM 区间、曲风家族都按它定。按视角人物此刻的处境和剧本写的反应判断，不按事件类型套：临终戏里女儿写的是冷眼旁观，就是疏离、克制，不是悲恸；同样是追逐，主角被动逃命、孤立无援时是紧张或推进；主角主动出击、反击得手时是释放。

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
| 铜管 | 力量、英雄、威胁 | 高潮重音 |
| 打击乐 | 能量、冲击、紧迫 | 动作、追逐、推进 |
| 钢琴 | 亲密、孤独、反思 | 独白、失去、回忆 |
| 合唱 | 神圣、规模、恐惧 | 史诗、超自然（纯器乐时慎用） |
| 电子（合成器、808、电子鼓组） | 现代、能量、疏离 | 都市、科幻、悬疑 |
| 吉他、电钢琴 | 现代、街头、情感 | 都市、犯罪、青春 |

低音区沉重压迫，中音区温暖日常，高音区脆弱、紧张或光亮。

**旋律放中高音区**：主奏走中高音区（锡口哨、小提琴、高把位大提琴、竖琴、钢琴中高音），低音只铺长音，不写律动型低音音型（如反复两个音的低音提琴）。手机外放放不出低频，低音区旋律也会和男声对白挤在一起。

**不重复**：每条音乐都要和本集其他条听起来不同，不写贯穿全集的固定动机或主题。相邻两条的主奏乐器、调、BPM 至少换两项；同一集里不出现主奏乐器、调、BPM 三项都相同的两条。

**BPM**：区间按第 1 节情绪家族表那一行取，再看这一条的剧本写法：短句、连续动作、短促台词取区间上三分之一；长描写、长台词、停顿凝视取下三分之一；其余取中段。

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
- 主奏优先用 SA3 擅长的音色：钢琴、合成器 lead、电吉他、电钢琴、大提琴、小提琴、拨弦合成器；不用 `muted violin`、`breathy clarinet` 这类加了特殊处理的说法。
- 每条都写 `clear melody`，包括轻的条和垫底条。不写 `leaving room for dialogue`、`ambient`、`drone` 作主体。

每条必须写到七项：

1. 情绪词，只一个，例如 `grieving`、`dread`、`resolute`、`tender`
2. 调性，一条内不转调：`A minor, no key change`、`D dorian, no key change`
3. 主奏，只一件，全程在：`solo cello carries the melody throughout`
4. 演奏法：`legato`、`spiccato`、`tremolo`、`muted`、`breathy`、`plucked`
5. 律动：`steady half-time pulse`、`driving eighth-note ostinato`
6. 编配关系：`low strings answer the gaps in the melody`
7. 制作质感，和曲风一致：管弦写 `warm concert hall reverb`、`close-mic strings`；流行、电子写 `punchy modern mix`、`sidechained pads`、`tight 808s`；原声写 `intimate close-mic`、`dry room`

不写负面提示词，集和条目都不写 `negative`：SA3 不生成能听清的人声和歌词，偶尔出的人声质感由正文里的 `no vocals` 压住。

情绪：
- 靠乐器和编配表达，不堆形容词。悲伤：`solo cello`、`descending melodic lines`、`long pauses between phrases`；恐惧：`low cello ostinato`、`no release`；紧迫：`driving synth arpeggio`、`trap hi-hats`、`constant forward momentum`；坚定：`rising synth lead`、`steady four-on-the-floor kick`。
- 不裸用 `epic`、`dark`、`cinematic`、`trailer`、`riser`、`impact`，要用就写清乐器、编制、质感（`low cello drone with muted horns`）。
- `For …` 写第 4 节的潜台词，不写动作：`For a mother's love as she sacrifices herself to save her son`。
- 不写音效、艺术家、乐队、影视原声名。

力度，和 `level` 一致：
- level 0–2：`soft`、`gentle`、一两件乐器，旋律仍清楚；不写 `pianissimo`、`sparse`；非 `bed` 条可以有轻打击（`soft frame drum`）。
- level 3–5：`mezzo-forte`，鼓或打击层从第一小节就在。
- 只有两种条写 `no drums`：`bed` 条，和主峰前那条（写 `quiet, no drums`）。这两种条的律动由非打击乐器带（`pulsing piano eighth notes`、`plucked guitar ostinato`、`spiccato strings`），曲风照写家族变体，七项里的律动照写。
- 只有主峰条能写 `fortissimo`、`full band`、`full orchestra`。
- 主峰条必须高昂，是这条情绪的顶点：写 `fortissimo`、满编制和爆发点（`hits full intensity within the first 4 bars`）；不写 `restrained`、`subtle`、`sparse`、`never peaks`。编制服从情绪：
  - 释放、决心、推进、紧张、讽刺：流行、摇滚、trap 写 `full band`、`soaring synth lead` 或 `distorted guitar riff`、`hard-hitting drums and 808s`；管弦写 `full orchestra`、`brass melody`、`taiko and timpani`；都加 `crashing cymbals`。决心、推进的主旋律写上行（`rising anthemic melody`）；紧张写 `pounding pulse`、`low brass stabs`。
  - 揭示：同样满编制，旋律改长音（`broad sustained melody`），鼓写 `slow heavy hits`。
  - 悲恸、亲密、回忆：`piano and cello over full strings` 或 `over wide sustained pads`、`melody an octave up`、`slow heavy kick` 或 `timpani`、`a cymbal swell at the climax`，不用 trap 鼓组和合成 lead 主旋律。

调、弧线：
- 相邻两条换调，按两条情绪的关系判断：
  - 同一情绪升级、或情绪相近（紧张 → 推进、悲恸 → 回忆）：近关系调，即关系大小调或上下五度（A minor ↔ C major / D minor / E minor）。
  - 情绪方向反转（悲 ↔ 燃、恐惧 ↔ 决心、压迫 ↔ 释放）或时间跳跃：远关系调，即三度关系或同主音大小调互换（A minor ↔ C# minor / F minor / A major）。
  - 拿不准时按观众听感判断：想让人觉得「接着发展」用近关系，想让人觉得「变天了」用远关系。
  - 和判定表对应：第 3、5 条用远关系；第 4 条（含超过 45 秒的拆条）用近关系；第 1 条按上面的情绪关系判断。相邻两条不能同调。
- 判定表第 4 条（同向升级）的条写弧线：`starts sparse, builds steadily`；只有这条是主峰时才写 `builds steadily to full band`（管弦写 `full orchestra`）。同一条又是主峰前那条时，只写 `slowly tightening`，不写 build。
- 集尾那条有钩子时写 `ends unresolved on a suspended chord, left hanging`。

反例：
- `epic, beautiful, emotional, high quality`：全是评价词。
- `sad, melancholic, lonely`：同义情绪叠加。
- `heart-pounding chase with sword clashes`：写了音效。
- 一条里「先紧张后悲伤再燃」：一条多种情绪。
- 主峰条写 `restrained dynamics, never peaks`。

## 7. 提示词（ElevenLabs Music v2.5）

用 ElevenLabs 时，条目写 `styles`（数组，6–10 个标签）和 `text`，不写 `prompt`；ElevenLabs 会唱歌，每集写 `negative`: `["lyrics"]`，它没有负面参数，调用方把它拼进提示词末尾（`No lyrics.`）；不写 `palette` 字段，底色放进每条 `styles`。
- `styles` 管整体：曲风、情绪、BPM、调式、`instrumental`、主奏乐器、录音质感。`text` 写时间顺序（`Start with just … then bring in …`）、旋律走向、力度和潜台词（`For …`）。两者不重复。
- 乐器带性格：`breathy tin whistle`、`close-mic cello with audible bow`。
- 第 5、6 节的力度、主峰、换调、弧线规则同样适用。

## 8. 按反馈修改

输入里附带上一版 plan.json 和修改意见时，在上一版上改，不重新规划。一次只处理一条意见，只改该行列出的内容，其他不动。BPM 调整不超出该条戏剧作用的区间。

| 反馈 | 怎么改 |
|---|---|
| 不够悲 | 换独奏乐器（大提琴、钢琴），慢 5–10 BPM，`descending melodic lines`，打击只留 `slow heavy kick` |
| 不够燃 / 高潮平 | 加 5–10 BPM 或加节奏层，再加满编制；确认是 level 6、前一条 ≤ 2 |
| 太满 / 抢台词 | 去掉一层，主奏改长音，按垫底重写 |
| 太俗 / 像预告片 | 删 `epic`、`cinematic`，换成具体乐器和质感 |
| 和剧不搭 | 重新推导 `palette` |
| 没起伏 | 按第 5 节重排 level，核对力度词 |

## 9. 输出前核对

不满足就改 plan，再核对一遍。能执行脚本时运行 `python3 scripts/check.py plan.json`，它逐集检查第 5 节四条强度规则、提示词词数、视角字段、BPM 区间和相邻换调的远近，退出码非 0 就按输出改：

- 每集都有一项 `episodes`，每集一个主峰。
- 每条有 `pov` 和 `pov_evidence`；反派作视角时三项条件都在剧本里找得到；群像、路人没有单独作视角。
- 每条 `duration` 在 10–45 秒内（集尾钩子可短于 10 秒）、一个情绪词，`basis` 对得上判定表条目，有 `from` 和 `to`。
- 四条强度规则全部满足，`bed` 条 level ≤ 2。
- 力度和 `level` 一致，只有主峰条满编制、有爆发点，编制服从情绪；`no drums` 只出现在 `bed` 条和主峰前那条。
- 每条一件主奏、在中高音区、七项写全，曲风是真实曲风标签、按「情绪 → 视角 → 强度」从偏好曲风推出、`basis` 写了推导，SA3 不写 `negative`、ElevenLabs 的 `negative` 只有 `lyrics`，没有裸用 `epic` / `dark` / `cinematic`。
- 不重复：相邻两条主奏、调、BPM 至少换两项；同集没有三项全同的两条。
- BPM 在戏剧作用对应的区间内；相邻两条换了调，远近和情绪关系对得上。

## plan.json

```json
{
  "episodes": [
    {
      "episode": "第1集",
      "palette": "Western dark fantasy, serious. Preferred: orchestral film score. Genres: orchestral film score, epic orchestral, pop ballad. Tin whistle, celtic harp, piano, cello, strings, low brass; warm concert hall reverb.",
      "cues": [
        {"name": "M01_恐惧压迫", "from": "▲远处火把连成一条线", "to": "颚颌（举着那截断角）：地契。在哪？", "duration": 38, "level": 2, "bed": true, "pov": "尼诺（主角）", "pov_evidence": "▲地窖里尼诺的眼泪唰地下来。他咬住自己的手，没出声。", "basis": "0 紧张；开场。偏好：主角 × 紧张 × level 2 → suspense film score", "prompt": "TrackType: Music. ..."},
        {"name": "M02_悲恸", "from": "▲麦克斯满脸是汗", "to": "▲尼诺抹了把眼泪把怀表和租约塞进怀里", "duration": 20, "level": 6, "pov": "尼诺（主角）", "pov_evidence": "▲尼诺从木板缝里看见火光。他捂住嘴，浑身发抖。", "basis": "3 悲恸；梅拉撞刀，情绪反转。偏好：主角 × 悲恸 × level 6 → orchestral film score", "prompt": "..."}
      ]
    }
  ]
}
```
- `episodes`：输入有几集就几项，按剧本顺序；`episode` 用剧本里的集名。
- `name`：编号 + 情绪（`M01_恐惧压迫`），每集从 M01 起编，改版不重新编号；在两条之间插入新条时用 `M02a_…`。
- `from` / `to`：这条覆盖的第一句和最后一句剧本原句，摘到能唯一定位即可。相邻两条首尾相接，不重叠、不留空。
- `duration`：按第 2 节估的秒数，取整。
- `pov`：视角人物 + 类型（主角 / 配角 / 反派 / 被针对的人 / 双人 / 过去的自己），双人写两个名字。
- `pov_evidence`：第 3 节判出视角的那一步所依据的剧本原句，原样摘录：第 1 步摘主观视角描写，第 2 步摘处境变化的那句，第 3 步摘反应描写（群像反应也算）；不摘人物出场、外貌、环境描写。判到第 5 步时写「无明写视角，归主角」。
- `basis`：判定表编号 + 戏剧作用 + 理由，末尾写偏好推导。
- `negative`：SA3 不写；ElevenLabs 写 `["lyrics"]`。
