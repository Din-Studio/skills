# 提示词通用写法（ElevenLabs 与 SA3）

写 ElevenLabs 或 SA3 的提示词时读本文件，再读对应的模型文件。

## 借参考与速度

- 每条的提示词要用上覆盖它的那条参考的演奏效果和节奏听感，不只是用同一件乐器：速度和拍号跟那场戏走（见下面的 BPM），演奏效果 SA3 写在主奏句和弧线里，ElevenLabs 写在 `text` 的情绪顺序里。

**BPM**：借的那场戏的速度说得出时跟它走，拍号也跟它走；它不在情绪家族表那一行的区间里时仍跟它走，在 `basis` 里写「速度跟所借的戏」。说不出时区间按SKILL.md 第 1 节情绪家族表那一行取，区间里取多少看这一条的剧本写法：短句、连续动作、短促台词偏快，长描写、长台词、停顿凝视偏慢。

## 情绪

- 靠乐器和编配表达，不堆形容词。悲伤：`solo cello`、`descending melodic lines`、`long pauses between phrases`；恐惧：`low cello ostinato`、`no release`；紧迫：`driving synth arpeggio`、`trap hi-hats`、`constant forward momentum`；坚定：`rising synth lead`、`steady four-on-the-floor kick`。
- 不裸用 `epic`、`dark`、`cinematic`、`trailer`、`riser`、`impact`，要用就写清乐器、编制、质感（`low cello drone with muted horns`）。
- `For …` 写 SKILL.md 第 4 节的潜台词，不写动作：`For a mother's love as she sacrifices herself to save her son`。
- 不写音效、艺术家、乐队、影视原声名。

力度，和 `level` 一致：
- level 0–2：`soft`、`gentle`、一两件乐器，旋律仍清楚；不写 `pianissimo`、`sparse`；非 `bed` 条可以有轻打击（`soft frame drum`）。
- level 3–5：`mezzo-forte`，律动层从第一小节就在：鼓、打击，或借的那场戏里带脉冲的乐器。
- `bed` 条写 `no drums`，律动由非打击乐器带（`pulsing piano eighth notes`、`plucked guitar ostinato`、`spiccato strings`），曲风照写家族变体，律动照写。
- 只有主峰条能写 `fortissimo`、`full band`、`full orchestra`。
- 主峰条必须高昂，是这条情绪的顶点：写 `fortissimo`、满编制和爆发点（`hits full intensity within the first 4 bars`）；不写 `restrained`、`subtle`、`sparse`、`never peaks`。一条只有十几到几十秒，慢慢叠上去来不及到顶，所以借的那场戏是渐强写法时，也在前 4 小节到顶：第一小节只用一部分编制，第 2–4 小节用鼓过门或渐强加满，不从第一拍就全体齐奏；旋律从中音区起，第一句往上走。编制服从情绪，乐器从这一条的曲风和 `borrow` 里取；下面是各类情绪常见的满编制写法，`borrow` 写到的以它为准：
  - 释放、决心、推进、紧张、讽刺：流行、摇滚、trap 写 `full band`、`soaring synth lead` 或 `distorted guitar riff`、`hard-hitting drums and 808s`；管弦写 `full orchestra`、`brass melody`、`taiko and timpani`；常加 `crashing cymbals`。决心、推进的主旋律写上行（`rising anthemic melody`）；紧张写 `pounding pulse`、`low brass stabs`。
  - 揭示：同样满编制，旋律改长音（`broad sustained melody`），鼓写 `slow heavy hits`。
  - 悲恸、亲密、回忆：`piano and cello over full strings` 或 `over wide sustained pads`、`melody an octave up`、`slow heavy kick` 或 `timpani`、`a cymbal swell at the climax`，不用 trap 鼓组和合成 lead 主旋律。

调、弧线：
- 相邻两条不同调。换近还是换远按听感判断：想让人觉得「接着发展」（同一情绪升级、情绪相近）用近关系调，即关系大小调或上下五度（A minor ↔ C major / D minor / E minor）；想让人觉得「变天了」（情绪反转、时间跳跃）用远关系调，即半音化的三度关系（A minor ↔ C# minor / F minor）。同主音大小调互换（A minor ↔ A major）不是变天，是同一处由暗转明，听起来就是「胜利到来、天亮了」，只在剧情真是胜利时用。
- SKILL.md 判定表第 4 条（同向升级）的条写弧线：`starts sparse, builds steadily`；只有这条是主峰时才写 `builds steadily to full band`（管弦写 `full orchestra`）。
- 集尾那条有钩子时写 `ends unresolved on a suspended chord, left hanging`。

反例：
- `epic, beautiful, emotional, high quality`：全是评价词。
- `sad, melancholic, lonely`：同义情绪叠加。
- `heart-pounding chase with sword clashes`：写了音效。
- 一条里「先紧张后悲伤再燃」：一条多种情绪。
- 主峰条写 `restrained dynamics, never peaks`。

## 输出前核对

- 力度和 `level` 一致，只有主峰条满编制、有爆发点，编制服从情绪；`bed` 条写了 `no drums`。
- BPM 在戏剧作用对应的区间内，或跟所借的戏走并在 `basis` 里写明了；相邻两条换了调。
- 每条提示词用上了覆盖它的那条参考的演奏效果和节奏听感。
- 没有裸用 `epic` / `dark` / `cinematic`。
