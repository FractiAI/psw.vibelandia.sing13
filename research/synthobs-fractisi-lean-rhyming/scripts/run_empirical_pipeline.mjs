import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { runAll } from '../src/experiments.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const dataDir = path.join(__dirname, '../data');
fs.mkdirSync(dataDir, { recursive: true });

const receipt = runAll();
fs.writeFileSync(path.join(dataDir, 'empirical_receipt.json'), `${JSON.stringify(receipt, null, 2)}\n`);
const md = `# FRAC-TISI-LEAN-001 receipt

**Verdict:** ${receipt.verdict}  
**Score:** ${receipt.score}  
**Toolchain:** ${receipt.leanToolchain}  
**Project:** \`${receipt.leanProject}\`

| Exp | Name | Pass |
|-----|------|:----:|
${receipt.experiments.map((e) => `| ${e.id} | ${e.name} | ${e.pass ? 'YES' : 'NO'} |`).join('\n')}

Honesty: ${receipt.honesty}
`;
fs.writeFileSync(path.join(dataDir, 'empirical_receipt.md'), md);
console.log(JSON.stringify({ ok: receipt.allPass, score: receipt.score, verdict: receipt.verdict }, null, 2));
if (!receipt.allPass) process.exit(1);
