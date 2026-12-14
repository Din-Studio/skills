# 主题曲范例

- 标准范例：《驯服暗夜狼王》Seed Audio 1.5
- 律动按题材改写的范例：《公爵的假面新娘》v4，Seed Audio 1.5
- 中文歌词参考：《猎物的王冠》《大码仙母逆袭记》
- Suno MV 格式示例：《驯服暗夜狼王》A 剧情版

## 标准范例：《驯服暗夜狼王》Seed Audio 1.5，76s，无破音

歌曲 json（`prompt` 不含歌词，下游把 `lyrics` 接在后面）：

```json
{
 "title": "I Bought a Canary（驯服暗夜狼王）",
 "lang": "en",
 "target_seconds": 90,
 "reference_audio": "女主音色_5s.mp3",
 "prompt": "音频规格：采样率约为40.00 kHz，双声道。整体为暗黑浪漫流行风格的狼人题材主题曲，危险、诱惑、势均力敌的拉扯。\n总时长 76 秒。这是一首完整的带人声歌曲，全程用旋律演唱，不是朗读，也不是说唱。\n音乐：G 小调，全曲不转调，4/4 拍，每分钟 108 拍，紧凑的推进律动：低音合成器与断奏低音弦乐每拍八分音符推进，军鼓落在第 2、4 拍，弦乐用锋利的跳弓。不要嘻哈踩镲，不要电吉他。\n人声：女歌手（@音频1）用@音频1的音色，以英语清晰演唱，女中音。全曲主唱旋律保持在女中音的中低音区，副歌只比主歌高四度左右，不要高音长音，不要撕裂式的胸声嘶喊；副歌的力量来自更重的咬字、切分节奏和叠加的合唱，而不是更高的音。每句句尾短促收住、落在拍上；高音和长音全部交给背景合唱团。\n声音脚本：\n[0s:2s] 弦乐与低音两记短促重音，立刻进入人声。\n[2s:18s] 主歌：只有低音推进、断奏弦乐和像心跳一样的低沉鼓点，空间很干、很近；女歌手压低声音、带气声，咬字密集、节奏紧，像在耳边下命令。\n[18s:27s] 预副歌：弦乐跳弓固定音型逐小节加密，军鼓滚奏渐强，语气越来越急；[27s:28s] 全部乐器突然停住一拍，只剩一口吸气。\n[28s:46s] 第一段副歌：全编制猛然砸入，定音鼓、低音铜管和弦乐重音齐落，女歌手咬字有力、节奏切分；背景合唱团在高八度唱长音托住旋律。\n[46s:72s] 最后一段副歌：在第一段副歌基础上再加厚，合唱团更大、加入拍手般的打击乐，是全曲最紧、最满的地方；主唱音高与第一段副歌相同，不升高。\n[72s:76s] 唱完最后一句，全乐队一记短促重击收束，干脆结束，不留长尾音。\n女歌手（@音频1）按以下歌词逐句演唱，段落标签不唱出来：",
 "lyrics": "[Verse]\nMoonlight on the iron cage\nGold in my hand to buy your name\nYou bowed your head and called me Master\nSilver ring around your neck\n\n[Pre-Chorus]\nSoft by day, at night a beast\nYou let me think I held the leash\n\n[Chorus]\nI bought a canary, I crowned a king\nBound by the moon, bound by the ring\nEvery vow you made was fake\nBut your heart was mine to take\n\n[Final Chorus]\nI bought a canary, I crowned a king\nBound by the moon, bound by the ring\nBreak the chain and take my hand\nRule with me, we take the land"
}
```

同一题材、同一 hook、同一参考音色下，v1.0 规则版（句尾 lie/mine/sky/night、副歌胸声长音、最后升调、只写总时长）在 “sky” 冲到 E5 以上唱呲。

## 律动按题材改写的范例：《公爵的假面新娘》v4，Seed Audio 1.5 男中音，75.6s，无破音

与狼王标准模板相比只改了风格、乐器、男声和「音乐」行的律动（探戈重音在第 1 拍和第 4 拍后半拍）。同样歌词但照抄狼王律动的 v3，听感变成流行推进，明显不如 v4。

```json
{
 "title": "Behind the Mask v4 探戈律动 (公爵的假面新娘)",
 "lang": "en",
 "target_seconds": 90,
 "reference_audio": "伊森音色_3s.mp3",
 "prompt": "音频规格：采样率约为40.00 kHz，双声道。整体为欧洲宫廷暗黑探戈流行风格的主题曲，危险、暧昧、步步紧逼。\n总时长 76 秒。这是一首完整的带人声歌曲，全程用旋律演唱，不是朗读，也不是说唱。\n音乐：D 小调，全曲不转调，4/4 拍，每分钟 112 拍，探戈律动：每小节重音落在第 1 拍和第 4 拍后半拍，低音提琴与班多钢琴短促断奏，弦乐用锋利的跳弓。不要电子鼓，不要嘻哈，不要电吉他。\n人声：男歌手（@音频1）用@音频1的音色，以英语清晰演唱，男中音。全曲主唱旋律保持在男中音的中低音区，副歌只比主歌高四度左右，不要高音长音，不要撕裂式的胸声嘶喊；副歌的力量来自更重的咬字、切分节奏和叠加的合唱，而不是更高的音。每句句尾短促收住、落在拍上；高音和长音全部交给背景合唱团。\n声音脚本：\n[0s:2s] 班多钢琴与弦乐两记短促重音，立刻进入人声。\n[2s:18s] 主歌：只有低音推进、断奏弦乐和像心跳一样的低沉鼓点，空间很干、很近；男歌手压低声音、带气声，咬字密集、节奏紧，像在耳边说秘密。\n[18s:27s] 预副歌：弦乐跳弓固定音型逐小节加密，军鼓滚奏渐强，语气越来越急；[27s:28s] 全部乐器突然停住一拍，只剩一口吸气。\n[28s:46s] 第一段副歌：全编制探戈管弦乐猛然砸入，定音鼓、低音铜管和弦乐重音齐落，男歌手咬字有力、节奏切分；背景合唱团在高八度唱长音托住旋律。\n[46s:72s] 最后一段副歌：在第一段副歌基础上再加厚，合唱团更大、加入拍手般的打击乐，是全曲最紧、最满的地方；主唱音高与第一段副歌相同，不升高。\n[72s:76s] 唱完最后一句，全乐队一记短促重击收束，干脆结束，不留长尾音。\n男歌手（@音频1）按以下歌词逐句演唱，段落标签不唱出来：",
 "lyrics": "[Verse]\nLace around my throat, a borrowed name\nI learned to smile and play the game\nEvery candle knows I'm lying\nEvery step a careful dance\n\n[Pre-Chorus]\nBut your eyes keep reading me\nLike you've known me all along\n\n[Chorus]\nBehind the mask, you knew my name\nBehind the veil, you lit the flame\nI ran, I hid, I wore the lace\nYou saw the truth behind my face\n\n[Final Chorus]\nBehind the mask, you knew my name\nEvery scar a vow, the same\nTear the lace and take my hand\nCrown me where I stand"
}
```

## 中文歌词参考：《猎物的王冠》（复仇题材）

只参考歌词写法：第一人称写情绪、不复述剧情，核心意象「猎物 / 王冠」贯穿副歌，弧线是痛 → 隐忍 → 誓言 → 清算。这首只有歌词，没有对应的 prompt。

```text
[Verse]
黑夜教会我沉默
把眼泪藏进火
笑着低下头
没忘记痛过

[Pre-Chorus]
心跳一声一声
数着清算那一刻

[Chorus]
我曾是猎物
如今戴上王冠
你给我的伤
我一笔一笔还

[Final Chorus]
我曾是猎物
如今戴上王冠
你欠下的账
今天全部清算
从此这座城
没人再是猎物
```

## 中文歌词参考：《大码仙母逆袭记》（合家欢 / 自我接纳题材）

只参考歌词写法：核心句「标准错了，不是我」做 hook，弧线是被否定 → 接纳自己 → 邀请大家。这首只有歌词，没有对应的 prompt；其中的 `[Bridge]` 是旧结构，照现在的规则要去掉。

```text
[Verse]
他们说要瘦一点
把光芒藏起来
可我的笑声
本来就很大

[Pre-Chorus]
把音乐开大声
谁都可以进来

[Chorus]
大大的心 大大的我
标准错了 不是我
牵起手 一起唱歌
每个人都有位子坐

[Bridge]
就算哪天 觉得不够好
也有人刚好爱这样的我

[Final Chorus]
大大的心 大大的我
标准错了 不是我
大家一起 唱成一首歌
每个人都有位子坐
```

## Suno MV 格式示例：《驯服暗夜狼王》A 剧情版

演示 Suno 字段、器乐窗和交接表怎么写，`style` 用 `mv.md` 的 A 模板填写，没有经过网关生成和试听。交接表的动作组来自 Canvas MV Agent 里狼王 MV 的写法：手腕被按住、雪地里抚狼、吻手，用 Same hands 串起威胁、记忆和反转。

```json
{
 "title": "Same Hands",
 "model": "suno",
 "lang": "en",
 "target_seconds": 60,
 "duration": 60,
 "vocal_gender": "Female",
 "style": "为《驯服暗夜狼王》做一首英文、60 秒的投流主题曲，歌里的“我”是被押进城堡的新娘，只写“她被他按住手腕，想起雪地里救过的狼，他吻她的手却不摘面具，还差她认不认得出他”。风格为暗黑浪漫管弦流行，4/4 拍，108 BPM，女中音。首副歌最后一个词和拖尾结束后，原曲由同一编曲直接生成两个完整小节的纯器乐桥段，给后期同期台词留频段。桥段停止主唱、和声、哼唱、口白、人声切片、呼吸与前句拖尾，保持伴奏和节拍；不要在歌曲中生成剧中对白。桥段后以清晰的重拍重进终极副歌，末尾留器乐。区分段落标签与唱词，标签不唱，纯伴奏段无词。",
 "lyrics": "[INTRO — INSTRUMENTS ONLY]\n\n[VERSE — SING]\nSame hands that held me down\nCold steel around my wrist\nI stroked a wolf in the snow\nI never knew his name\n\n[PRE-CHORUS — SING]\nNow you kneel and kiss my hand\nStill you keep the mask\n\n[CHORUS — SING]\nSame hands that held me down\nSame hands that kissed my wrist\nTake the mask and let me look\nWho stood with me in the frost\n\n[Instrumental Break - TWO FULL BARS, piano and drums only, NO VOCALS]\n\n[FINAL CHORUS — SING]\nSame hands that held me down\nSame hands that kissed my wrist\nTake the mask, I want the truth\nAre you the wolf I kept\n\n[OUTRO — INSTRUMENTS ONLY]",
 "mv": "A",
 "handoff": {
  "story": "她被他按住手腕，想起雪地里救过的狼，他吻她的手却不摘面具，还差她认不认得出他",
  "singer": "女主唱给戴面具的狼王",
  "forbid": [
   "狼王的真实身份"
  ],
  "groups": [
   {
    "id": "open",
    "seconds": [
     0,
     3
    ],
    "action": "雪夜城堡，她被押进门",
    "feeling": "紧张",
    "line": ""
   },
   {
    "id": "wrist",
    "seconds": [
     3,
     10
    ],
    "action": "他按住她的手腕",
    "feeling": "恐惧转为倔强",
    "line": "Same hands that held me down / Cold steel around my wrist"
   },
   {
    "id": "snow",
    "seconds": [
     10,
     16
    ],
    "action": "闪回：她在雪地里抚摸受伤的狼",
    "feeling": "温柔",
    "line": "I stroked a wolf in the snow"
   },
   {
    "id": "kiss",
    "seconds": [
     16,
     24
    ],
    "action": "他单膝跪下吻她的手",
    "feeling": "惊讶转为动摇",
    "line": "Now you kneel and kiss my hand / Still you keep the mask"
   },
   {
    "id": "chorus",
    "seconds": [
     24,
     38
    ],
    "action": "她伸手去碰面具，他没有躲",
    "feeling": "试探",
    "line": "Same hands that kissed my wrist / Take the mask and let me look"
   },
   {
    "id": "break",
    "seconds": [
     38,
     42
    ],
    "action": "他开口说一句话",
    "feeling": "停顿",
    "line": ""
   },
   {
    "id": "final",
    "seconds": [
     42,
     57
    ],
    "action": "面具边缘松动，镜头停在她的眼睛",
    "feeling": "动摇到追问",
    "line": "Are you the wolf I kept"
   },
   {
    "id": "outro",
    "seconds": [
     57,
     60
    ],
    "action": "黑场",
    "feeling": "悬念",
    "line": ""
   }
  ]
 }
}
```
