# 提示词（ElevenLabs Music v2.5）


用 ElevenLabs 时，条目写 `styles`（数组，6–10 个标签）和 `text`，不写 `prompt`；ElevenLabs 会唱歌，每集写 `negative`: `["lyrics"]`，它没有负面参数，调用方把它拼进提示词末尾（`No lyrics.`）；`palette` 照常写，仍不拼进提示词，每条用到的乐器和质感写进自己的 `styles`。
- `styles` 管整体：曲风、一个情绪词、BPM、调式、`instrumental`、主奏乐器、录音质感，以及这一条里会出现的律动层和伴奏层（如 `spiccato string ostinato`、`low taiko pulse`），包括后面才加进来的层。`text` 写这一条从头到尾怎么走。两者不重复。ElevenLabs 主要按 `styles` 和 `text` 开头定编制：开头只写了一件乐器、`styles` 里又没有后面要加的层，那些层通常出不来，整条会停在开头的稀疏写法里（实测第2集「雨里的冷」：开头写独奏钢琴，后面写的弦乐收紧和鼓四次都没有出来）。
- `text` 写丰富，110–200 个英文词上下，略超不用回头删。不写概括词，每一句都落到乐器、演奏法、音区、节奏、和声或力度上：写 `the cello holds one long low note under the piano`，不写 `emotional strings`。依次写：
  1. 情绪顺序，3–5 句，是 `text` 的主体。一条只有一种情绪，但它在条内有先后：怎么起、被什么推了一下、最后停在哪。按 SKILL.md 第 4 节站在主角的位置读到的先后写，每一步对应剧本里的一件事，写那一刻音乐具体变了什么：加哪一层、去哪一层、音区往哪走、力度怎么变。用 `Start with …`、`Then …`、`By the end …` 连起来。要逐步加重的条，第一句就让律动层轻轻出现（`from the very first bar, low strings play a quiet ostinato`），后面写它变响、变密、加声部，不写成「开头只有一件、后面再加进来」。冷、克制、压着的条不连用减法词（`quietly`、`sparse`、`long silences`、`drops out`、`never rising`）：模型会把整条生成成氛围音乐，甚至开头十几秒无声；写「力度稳、不变」时，同时写一层从第一小节响到最后的中高音区音型。各步之间情绪同向，只在同一套乐器里变，不换曲风、不换调、不换速度。
  2. 旋律，1–2 句：主奏在哪个音区、怎么走（上行、下行、级进、跳进、原地重复）、句子长短、句间留不留白。
  3. 和声和律动，1–2 句：`D minor chords over one held low bass note`；有鼓写鼓型，没有鼓写脉冲由谁给。
  4. 每件伴奏的角色和演奏法，各一句或半句。
  5. 这一条独有的情绪色彩，1–2 个短语，写主角此刻的状态，不写情绪词的同义词：`anger held in a closed fist`、`cornered with no one looking at her`。
  6. 潜台词 `For …`。
  结尾怎么停写在情绪顺序最后一步里：要撑到最后一秒的条写 `plays at full presence until the final second, with no fade-out`，要戛然停住的写停在哪一下（`stops dead on one final heavy hit`）。不写时 ElevenLabs 常在最后几秒淡出，压在剧本最后那句台词上。
- 反例：`Start with piano, then add strings. Tense and emotional throughout.`：情绪顺序只有一步，没有旋律、和声、律动，`emotional` 是概括词。
- 乐器带性格：`breathy tin whistle`、`close-mic cello with audible bow`。

## plan.json

条目写 `styles` 和 `text`，不写 `prompt`；每集写 `"negative": ["lyrics"]`。

## 输出前核对

- ElevenLabs 的 `text`：110–200 词上下，情绪顺序写了 3–5 步、每一步都写了音乐怎么变，旋律、和声、律动、各件伴奏都写到了，没有概括词。
- 每集的 `negative` 只有 `lyrics`。
