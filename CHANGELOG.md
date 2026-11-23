# drama-bgm 版本记录

测试素材：牧场 → 枯树林（98 秒）。音频和成片在 lingying-gateway 的 `.amp/in/bgm/` 下，目录名与版本号一致。

| 版本 | 改动 | 测试成片 |
| --- | --- | --- |
| v3 | 首版 skill：《BGM 规则》切分（情绪主体、换/不换判定表）+ 英文提示词规则 + palette；硬压，不对齐镜头 | `牧场_全片压制BGM_skill_v3.mp4`、`牧场_全片压制BGM_ElevenLabs_v3.mp4` |
| v4 | 高潮段规则：高潮条满编制、写爆发点、禁止压抑类措辞，压制时 +4 LU | `牧场_全片压制BGM_*_v4高潮.mp4` |
| v5 | 第 1 步读剧本定音乐方向（底色、主角动机、戏剧作用、潜台词）；`intensity` 三档响度，基准 -20 LUFS | `牧场_全片压制BGM_*_v5剧本推导.mp4` |
| v6 | 融合 cinematic-score / music-supervision / film-scoring：提示词八维度、唯一主奏、音区情绪、预告片陷阱词、垫底/主导、按反馈改哪个维度；固定编号 M01…；生成不覆盖（.rN 备份）+ generation-log.jsonl；`--only` 单条重跑 | `牧场_全片压制BGM_*_v6融合.mp4` |
| v7 | 剪辑组四条响度规则：level 0–6（1 档 = 2 LU，主峰 -16）、相邻差 ≥ 2 档、主峰前 ≥ 4 档、一集一个主峰、铺垫 ≤ 一半；新增 `check.py` 自查（规划 + 实测）；`mix.py` 输出纯 BGM 轨；提示词力度与 level 对齐；融合 ElevenLabs 专用提示词指南 | `牧场_仅BGM_*_v7响度.mp4`（原片已被微信清理，只压了 BGM） |
| v7.1 | 记录实测：ElevenLabs 照力度词出不同响度，Stable Audio 3 不会，起伏只能靠 `mix.py` 拉开 | `牧场_SA3_v8母亲主峰_*.mp4`（音频目录 `v8/`，用的是 v7.1 规则，主峰改为母亲之死） |
| v8.0 | 融合 cinefoundry 与 thatjuan/video-production：整部剧主题 + 关系动机（`motifs`，跨集复制）、BPM 跟剪辑节奏、全集最关键一刻留白 2–5 秒（切分表空档，不靠模型静音）、留白前与集尾两条写结尾形态（收束 / 悬而不决）、主峰出两版挑、垫底条排 level ≤ 3；`check.py` 查留白，铺垫占比改按有音乐时长算 | `牧场_SA3_v8.0_*.mp4`（音频目录 `v8.0/`） |
| v8.1 | 清理：ElevenLabs 调用收进 `scripts/gen_el.mjs`（key 走环境变量，去掉 Vercel 不支持的 composition plan 回退，加备份和日志）；删掉重复的参考链接、过时的「对白下方 4 LU」说法和已淘汰模型行；测试目录改按 tag 名命名 | 无新成片，规则不变 |

skill 的 v8.0 和牧场测试目录 `v8/` 不是同一版：`v8/` 用的是 v7.1 规则，为避免同名，skill 从 v8.0 起带小版本号。

v3、v4 早于版本控制，只留记录，没有 git tag；v5 起每版都有 tag。
