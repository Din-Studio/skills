# 提示词（Suno V6）

指定 Suno、Suno V6 或 Suno B 版时读本文件，不读 `prompt-common.md` 和其他模型文件。全剧顶层写 `"model":"suno"`，每段分别生成一份创作简报。按 SKILL.md 第 1–5 节决定曲风范围、视角、情绪、切点、强度与对白空间，按第 6 节修改、第 7 节核对。本文件和 SKILL.md 冲突时以本文件为准；SKILL.md 文末的 plan.json 示例是 SA3 写法，Suno 条目照下面的示例写。

- 保留 `genre_works`、`references`、`palette`、各段视角证据与 `basis`。参考桥段用于理解戏剧作用。把声音风格、人物处境和情绪变化交给 Suno。自由选择主奏、配器、速度、拍号、调性与和声，不强制相邻换调。不写 ElevenLabs 和 SA3 的模型格式、七项必填和词数要求。
- 每段 `duration` 保留原剪辑秒数，整数 1–45。仅集尾独立钩子可短于 10 秒，并标 `"hook":true`。`generation_duration` 可写可不写，写了必须等于 `max(16, duration)`，只用于生成；导出时总按此重算。起止原句、后续片段位置与时间线均按剪辑时长。例：12 秒的判决戏请求 16 秒，下一段仍在 12 秒后开始。
- 每段写单个英文 `style`，1–1000 字符。写影视纯音乐用途、剧集风格、人物关系和此刻得失、站在谁一边、表情与真实心理的差别、同一情绪怎样推进、高潮或收尾方式、对白留白与手机外放要求。短段第一拍进入情绪。禁止歌词、对白原句、人声、音效，以及影视作品、艺术家、作曲家和乐队的名字。整集和条目省略 `negative`，条目省略 `prompt`、`styles`、`text`。
- 0–2 档轻而清晰，bed 无鼓；3–5 档有推进感；6 档是全集唯一爆发点。冷峻保持存在感，悲恸和亲密优先给对白留空间。修订时直接改情境与走势。只有用户指定或纠偏时才加入具体乐器和节奏指令。
- 示例片段（其他字段照旧）：`{"duration":12,"generation_duration":16,"style":"Instrumental dark fantasy underscore. Four guards discover their seemingly invincible commander has been risking his life for them. Through their eyes, let disbelief soften into quiet grief. Stay close and restrained under the voices. Leave his last confession exposed. Hold the silence before the answer. Clear on phone speakers, no vocals or effects."}`。
- 参考素材：输入给了某段可用的素材直链时，该段写一类参考，字段名同网关：`videos`（该场的画面片段，1 条，mp4/mov/webm）、`images`（剧照或海报，1–5 条）、`audios`（已定的主题或上一段选中的 BGM，1–4 条，mp3/wav）、`midis`（主旋律动机，1 条，mid/midi）。只用输入里给的链接，不编造、不拿成片或本地路径凑。参考段照写 `style` 和剪辑 `duration`，不写 `generation_duration`：参考生成是非自定义模式，不能指定时长，回来常有一两分钟，按剪辑长度裁切；也不卡画面节点。纯音乐参考只走 KIE 路线，MIDI 参考固定用 v6.1。MIDI 只能是原创旋律：公开曲目的 MIDI（含冷门曲）会被上游版权识别拒绝（known recording，不扣费）。MIDI 参考的成品长度大致跟着 MIDI 走，比视频、图片参考短。示例：`{"duration":13,"videos":["https://cdn.example.com/ep2_m06.mp4"],"style":"..."}`。
- 规划阶段只输出计划。下游按 `scripts/suno.py` 生成请求。每段一次请求，保留全部候选。实际时长以音频探测为准。接入和裁切见 README。

## 输出前核对

- 运行 `python3 scripts/check.py plan.json`。Suno 计划查字段、`duration`、`generation_duration`、`style` 和主峰，不查 BPM 和换调。
