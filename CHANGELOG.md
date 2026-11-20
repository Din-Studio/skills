# drama-bgm 版本记录

测试素材：牧场 → 枯树林（98 秒）。音频和成片在 lingying-gateway 的 `.amp/in/bgm/` 下，目录名与版本号一致。

| 版本 | 改动 | 测试成片 |
| --- | --- | --- |
| v3 | 首版 skill：《BGM 规则》切分（情绪主体、换/不换判定表）+ 英文提示词规则 + palette；硬压，不对齐镜头 | `牧场_全片压制BGM_skill_v3.mp4`、`牧场_全片压制BGM_ElevenLabs_v3.mp4` |
| v4 | 高潮段规则：高潮条满编制、写爆发点、禁止压抑类措辞，压制时 +4 LU | `牧场_全片压制BGM_*_v4高潮.mp4` |
| v5 | 第 1 步读剧本定音乐方向（底色、主角动机、戏剧作用、潜台词）；`intensity` 三档响度，基准 -20 LUFS | `牧场_全片压制BGM_*_v5剧本推导.mp4` |
| v6 | 融合 cinematic-score / music-supervision / film-scoring：提示词八维度、唯一主奏、音区情绪、预告片陷阱词、垫底/主导、按反馈改哪个维度；固定编号 M01…；生成不覆盖（.rN 备份）+ generation-log.jsonl；`--only` 单条重跑 | `牧场_全片压制BGM_*_v6融合.mp4` |

v3、v4 早于版本控制，只留记录，没有 git tag；v5 起每版都有 tag。
