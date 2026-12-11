#!/usr/bin/env node
/**
 * Probe environment blockers for official AgentDojo / OSWorld / SWE-bench / CodeCarbon.
 */
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');

function run(cmd, args) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', shell: true });
  return {
    status: r.status,
    stdout: (r.stdout || '').slice(0, 500),
    stderr: (r.stderr || '').slice(0, 500),
  };
}

const report = {
  probedAt: new Date().toISOString(),
  docker: run('docker', ['--version']),
  python: run('python', ['--version']),
  agentdojoImport: run('python', ['-c', 'import agentdojo; print(getattr(agentdojo,\"__version__\", \"ok\"))']),
  codecarbonImport: run('python', ['-c', 'import codecarbon; print(codecarbon.__version__)']),
  swebenchImport: run('python', ['-c', 'import swebench; print(\"ok\")']),
  osworldHint: 'Requires desktop/VM + multimodal agent stack — not probed beyond docker absence',
};

report.summary = {
  dockerAvailable: report.docker.status === 0,
  agentdojoImportable: report.agentdojoImport.status === 0,
  codecarbonImportable: report.codecarbonImport.status === 0,
  swebenchImportable: report.swebenchImport.status === 0,
  blockers: [],
};

if (!report.summary.dockerAvailable) report.summary.blockers.push('docker_missing → OSWorld smoke + SWE-bench Lite docker blocked');
if (!report.summary.agentdojoImportable) report.summary.blockers.push('agentdojo_not_installed → official package adapter not runnable');
if (!report.summary.codecarbonImportable) report.summary.blockers.push('codecarbon_not_installed → facility energy proxy not instrumented');
if (!report.summary.swebenchImportable) report.summary.blockers.push('swebench_not_installed');

mkdirSync(join(root, 'processed_results'), { recursive: true });
writeFileSync(join(root, 'processed_results', 'blocker-probe.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report.summary, null, 2));
