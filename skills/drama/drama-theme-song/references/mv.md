# MV 歌曲：情感线、交接表与 A/B 写法

歌曲用在短剧 MV 时读本文件。本文吸收自张海鹏交接的 Canvas MV Agent v3.3.0，只保留写歌部分。选镜、剪辑、合成、卡点渲染、审片和交付不在本 skill 内。

## 选模式

| | A 剧情版 | B 节拍版 |
|---|---|---|
| 目标 | 让人想追下一集 | 让人停下来 |
| 歌词 | 补人物的内心和反差，跟着动作组走 | 短句、强读词，给动作留重拍和停顿 |
| 剧情 | 观众能复述出人物、困境和转折 | 只看谁受到什么冲击、情绪怎么变 |
| 提示词 | 第 5 节 A 模板 | 第 5 节 B 模板 |

用户没说用哪种，就问。两版用同一套字段和校验。Seed Audio 和 Suno 都能做 MV：第 1–4 节两个模型通用；Seed Audio 的 prompt 仍按 `seed-audio.md` 模板写，第 5 节的提示词模板只用于 Suno。

## 1. 导演六问和情感线

先读完整剧本，逐条回答，答不清就回去补读，不往下写：

1. 歌里的「我」是谁，和对手是什么关系？
2. 此刻想得到什么？
3. 谁或什么在阻碍？
4. 哪组动作把情绪推到最高？
5. 最后留给观众哪个具体问题？
6. 同一部剧做多条 MV 时，这条和其他几条的场景、视角、观看动机有什么不同？

然后用一句话写情感线：「谁想做什么，谁拦着，她做了什么，关系因此怎么变，最后还差哪个答案」。一条 MV 只写一条线。

把剧情事实分成五类：画面可见、需要最少文字交代、只有剧本知道、角色感受、不能揭晓。后两类只能用主观表达或留白处理，不能写成已经发生的事。

## 2. 作词交接表

交接表写在歌曲 json 的 `handoff` 字段里，有两种来源：

- **有分镜或视频提示词**：按其中的逐镜头秒数切出动作组。这种做法在画布上也能用，不需要截图或剪辑时间线。
- **没有分镜**：按歌曲结构直接分配秒数，每段人声对应一个动作组。

```json
"handoff": {
  "story": "她被他按住手腕，想起雪地里救过的狼，他吻她的手却不摘面具，还差她认不认得出他",
  "singer": "女主唱给狼王",
  "forbid": ["狼王的真实身份"],
  "groups": [
    {"id": "wrist", "seconds": [0, 8], "action": "他按住她的手腕", "feeling": "恐惧转为倔强", "line": "Same hands that held me down"},
    {"id": "look", "seconds": [8, 12], "action": "她回头看他", "feeling": "动摇", "line": ""}
  ]
}
```

- 上面只截了两组；完整示例见 `examples.md` 的 Suno MV 示例。
- `groups` 从 0 秒开始首尾相接，最后一组结束于 Suno 的 `duration`（参考生成没有 `duration`，结束于 `target_seconds`），或 Seed Audio prompt 里的「总时长」。
- `line` 是这一组的拟词，多句用 ` / ` 分开；器乐窗和纯伴奏段写空串。拟词要按顺序出现在 `lyrics` 里。
- `forbid` 列出不能唱出来的事实，至少一条。
- 只为看得见的变化写歌：表示已发生的动作，画面里要有依据。链子断之前可以唱害怕，抱稳以后才唱「不肯放手」。

## 3. 写歌词

- 开头尽快给旋律；副歌用短句反复；最后一句留下第 1 步的问题。
- 选一两个能反复出现的意象，让它在副歌里改变意思。例：狼王 MV 用 Same hands 串起威胁、记忆和反转。
- 检查副歌里的「我、你、她」：听的人要能分清唱的是谁。
- 连续几个动作只唱一次选择和一次感受，其余交给画面。

## 4. 器乐窗和同期对白

- 在第一段副歌后留 1–2 小节无人声的器乐窗，优先两小节，写法见 `suno.md`。Seed Audio 的五段模板没有器乐窗，MV 要留对白时用 Suno。
- 同期台词默认取主角或 CP 的原声，必须能单独听懂，并且承担情绪转折。也可以用反派的一句引出主角反击。
- 每段器乐窗放 1–2 句，全片最多 3 句，每句不超过 5 秒。窗口放不下整句就不放。

## 5. 提示词模板

只用于 Suno。两段模板原样取自 Canvas MV Agent，填进 `style`；方括号和〔〕换成本剧的实际内容。

**A 剧情版**

> 为〔剧名〕做一首〔实唱语言、时长〕的投流主题曲，歌里的“我”是〔角色〕，只写〔情感线〕。风格、拍号、BPM 和实歌词为〔填写〕。首副歌最后一个词和拖尾结束后，原曲由同一编曲直接生成两个完整小节的纯器乐桥段，给后期同期台词留频段。桥段停止主唱、和声、哼唱、口白、人声切片、呼吸与前句拖尾，保持伴奏和节拍；不要在歌曲中生成剧中对白。桥段后以清晰的重拍重进终极副歌，末尾留器乐。区分段落标签与唱词，标签不唱，纯伴奏段无词。

**B 节拍版**

> [character, dilemma, genre and voice]. Start on beat one with a dry kick and a short sung hook. No intro. Two separated accents in the first three seconds for [gesture] and [impact]. Leave space for the reaction. Tight syncopated snare, distinct bass attacks and a brief stop before the turn. Two full instrumental bars without lead, backing vocals or vocal tails for dialogue. Build back into a second peak on [choice], then a short unresolved instrumental outro. No spoken words or sound effects.

A 模板里的「实歌词」写在 `lyrics`，不重复填进 `style`：歌词会随 `prompt` 提交，填进 style 会重复，也容易超过 1000 字符。

B 版歌词用短句，强读词、低鼓和停顿给动作留位；按动作间隔和情绪选拍速。
