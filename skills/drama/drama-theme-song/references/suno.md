# Suno V6 写法

歌曲 json 的 `model` 是 `suno` 时读本文件。Suno 走网关的统一入口 `Suno`（旧的「Suno 音乐生成」已下线），写歌用 `operation: "generate"`。一次请求返回两首候选，按次计费（2026-12 约 0.51 元），价格与时长无关。

## 能力边界

- 默认用自定义模式：歌词、风格描述、歌名、歌手性别、时长都是文字。人给了参考素材时用参考生成，见下文「参考生成」。Suno 不能指定歌手音色，所以没有 `reference_audio`，要用角色音色选 Seed Audio。
- **剧本原文不能放进歌词字段**：Suno 会把它当歌词唱出来，时长也会被拉长。剧情只能经过 SKILL.md 第 1 步和 MV 交接表提炼后，写成歌词和 `style`。
- **`duration` 最小填 16**：上游在 `duration=12` 时会返回 112–156 秒的歌（已提工单 TK-261214-G88NS55H），实测其他时长正常。和 drama-bgm 一样，请求秒数取 `max(16, 目标秒数)`。15 秒的投流短版按 16 秒请求。
- 实测时，原样请求的效果最好，所以不加 `negative_tags`、`max_mode`、`style_weight`、`weirdness_constraint`、`audio_weight`、`variety`、`audio_format`（2026-12 A/B 试听结论）。`max_mode` 还会让价格翻倍。
- 不用灵感模式（`custom=false`）：灵感模式不控制时长，歌词也由模型自己写。

## 歌曲 json 的模型字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `style` | 是 | 1–1000 字符，写法见下文 |
| `duration` | 是（参考生成不写） | 请求秒数，16–360 的整数，不超过 `max(16, target_seconds)` |
| `vocal_gender` | 是（参考生成不写） | `Male` 或 `Female`，按剧中「歌里的我」选 |

下游按下面的映射提交，`lyrics` 原样放进 `prompt`：

```json
{"model_id": "Suno", "input_data": {
  "operation": "generate", "version": "v6", "custom": true, "instrumental": false,
  "title": "<title>", "style": "<style>", "prompt": "<lyrics>",
  "vocal_gender": "<vocal_gender>", "duration": <duration>
}}
```

每首歌只提交一次，保存请求 ID。两首候选都保留，由人试听后挑一首。同一部剧已经有合格的歌，就直接复用，不为卡点或画面返工重新生成。

## 参考生成

人给了参考素材的直链时用，四类只选一类，字段名同网关：

| 字段 | 条数 | 后缀 | 用途 | 路线 |
|---|---|---|---|---|
| `audios` | 1–4 | mp3、wav | 已定的 BGM 主题或选中的上一版，让歌和配乐同一个声音 | APIMart、KIE |
| `videos` | 1 | mp4、mov、webm | MV 要配的剧中片段 | 只有 KIE |
| `images` | 1–5 | jpg、png、webp、bmp | 剧照或海报 | 只有 KIE |
| `midis` | 1 | mid、midi | 主旋律动机 | 只有 KIE，固定用 v6.1 |

- 参考生成是非自定义模式：不写 `duration`、`vocal_gender`，声线写进 `style`（如 `female vocal`）；歌名不随请求发送。
- 成品长度不受控，可能远超 `target_seconds`，也不卡画面。时长有硬上限（如投流 15/30 秒）时不用参考生成。MV 交接表仍按 `target_seconds` 规划。
- 歌词放进 `lyrics`，不放 `prompt`：两家都把 `lyrics` 当歌词唱。
- 参考音频每次约 0.58 元，视频、图片、MIDI 参考 0.51 元。实测（12-18）60 秒目标的歌：音频参考走 APIMart 回来 110–115 秒，视频参考走 KIE 回来 140–162 秒。MIDI 只能是原创旋律，公开曲目的 MIDI 会被上游版权识别拒绝（不扣费）；原创 MIDI 实测成功（纯音乐，成品长度大致跟着 MIDI 走）。

```json
{"model_id": "Suno", "input_data": {
  "operation": "generate", "version": "v6", "custom": false, "instrumental": false,
  "style": "<style>", "lyrics": "<lyrics>", "videos": ["<url>"]
}}
```

`videos` 换成实际写的那一类；MIDI 时 `version` 写 `v6.1`。

## 歌词标签

段落标签照 Canvas MV Agent 的模板写，标签不唱，纯伴奏段下面不写词：

```text
[INTRO — INSTRUMENTS ONLY]
[VERSE — SING]
[CHORUS — SING]
[Instrumental Break - TWO FULL BARS, piano and drums only, NO VOCALS]
[FINAL CHORUS — SING]
[OUTRO — INSTRUMENTS ONLY]
```

- 器乐窗写在实际歌词的中段。句子很短时可以把 `TWO FULL BARS` 改成 `ONE FULL BAR`。窗口秒数 = 小节数 × 每小节拍数 × 60 / BPM。对白规则见 `mv.md`。
- 投流短版只写一段 `[CHORUS — SING]`，hook 放第一行。
- 需要预副歌时写 `[PRE-CHORUS — SING]`。

## style 写法

`style` 填声线、剧情、情绪变化、节奏、重拍和间奏，并在 style 里重申器乐窗：优先两小节、允许一至两小节、无哼唱及尾音。MV 的 A 剧情版和 B 节拍版直接套用 `mv.md` 里的两段提示词模板，把方括号或〔〕换成本剧的实际内容。

## 常见错误

| 现象 | 原因 | 处理 |
|---|---|---|
| 要 12 秒，回来 112–156 秒 | 上游 `duration=12` 的问题 | 请求填 16，交付按 16 秒记 |
| 把整段剧情唱出来了 | 剧本原文放进了 `prompt` | `prompt` 只放 `lyrics` |
| 器乐窗里还有哼唱或拖尾 | 只在歌词里写了 break | style 里重申无哼唱及尾音；仍有就换另一首候选，不靠后期挖空人声 |
