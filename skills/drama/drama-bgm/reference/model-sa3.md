# 提示词（Stable Audio 3）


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
7. 制作质感：从参考作品的 `borrow` 里取，空间大小和干湿按这一条的处境判断，如 `warm concert hall reverb`、`punchy modern mix`、`intimate close-mic dry room`

不写负面提示词，集和条目都不写 `negative`：SA3 不生成能听清的人声和歌词，偶尔出的人声质感由正文里的 `no vocals` 压住。

力度、主峰、调和弧线按 `prompt-common.md`。

## plan.json

条目写 `prompt`，集和条目都不写 `negative`。

## 输出前核对

- 每条一件主奏、七项写全，`prompt` 不超过 70 个英文词。
- 集和条目都没有 `negative`。
