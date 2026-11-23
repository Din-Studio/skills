// 按 plan.json 调用 ElevenLabs Music v2.5（经 Vercel AI Gateway）生成每条 BGM。
//
// 用法: AI_GATEWAY_API_KEY=... node gen_el.mjs plan.json <输出目录> [名称 ...]
// 首次使用先在本目录 npm install。
// plan 条目用 styles（数组）和 text，全局 negative 是数组；拼成 "<styles>. <text>. No <negative>."。
// 每条时长 = (end - start) × 1.2 + 2.5 秒；已有音频先备份成 <名称>.r<N>.mp3，不覆盖。
import { generateSpeech } from 'ai';
import { appendFileSync, existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const MODEL = 'elevenlabs/music-v2.5';
const PRICE_USD_PER_SEC = 0.0025;
const MARGIN_MS = 2500, SLACK = 1.2; // 时长从剧本估算，多留 20% + 2.5 秒给下游裁剪

if (!process.env.AI_GATEWAY_API_KEY) throw new Error('AI_GATEWAY_API_KEY 未设置');
const [planPath, out, ...only] = process.argv.slice(2);
if (!planPath || !out) throw new Error('用法: node gen_el.mjs plan.json <输出目录> [名称 ...]');
const plan = JSON.parse(readFileSync(planPath, 'utf8'));
const cues = plan.cues.filter((c) => !only.length || only.includes(c.name));
if (only.length && cues.length !== only.length) throw new Error(`plan 中不存在: ${only}`);
mkdirSync(out, { recursive: true });

function backup(path) {
  if (!existsSync(path)) return null;
  let n = 1;
  while (existsSync(path.replace(/\.mp3$/, `.r${n}.mp3`))) n++;
  const dst = path.replace(/\.mp3$/, `.r${n}.mp3`);
  renameSync(path, dst);
  return dst;
}

await Promise.all(cues.map(async (c) => {
  const ms = Math.ceil((c.end - c.start) * 1000 * SLACK + MARGIN_MS);
  const negative = c.negative ?? plan.negative;
  const prompt = `${c.styles.join(', ')}. ${c.text.replace(/\.\s*$/, '')}. No ${negative.join(', no ')}.`;
  const r = await generateSpeech({
    model: MODEL,
    text: prompt,
    providerOptions: { elevenlabs: { musicLengthMs: ms, forceInstrumental: true } },
  });
  const path = join(out, `${c.name}.mp3`);
  const replaced = backup(path);
  writeFileSync(path, r.audio.uint8Array);
  appendFileSync(join(out, 'generation-log.jsonl'), JSON.stringify({
    time: new Date().toISOString(), model: MODEL, file: `${c.name}.mp3`, replaced,
    prompt, musicLengthMs: ms, cost_usd: +(ms / 1000 * PRICE_USD_PER_SEC).toFixed(4),
  }) + '\n');
  console.log(c.name, `${ms}ms`, replaced ? `备份 ${replaced}` : '');
}));
