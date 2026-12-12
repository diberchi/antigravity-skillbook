#!/usr/bin/env node
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const LOCK_NAME = '.codex-session-lock.json';
const SAFE_EXTENSIONS = new Set(['.md','.txt','.json','.yaml','.yml','.csv','.srt','.vtt','.py','.ps1','.mjs','.js','.cmd','.bat','.html','.css','.toml','.ini','.gitignore','.gitattributes']);
const MAX_BYTES = 20 * 1024 * 1024;

function parseArgs(argv) {
  const command = argv[0], rest = argv.slice(1);
  const options = { command, project: process.cwd(), message: 'chore: \u66f4\u65b0\u8de8\u96fb\u8166\u4ea4\u63a5', include: [] };
  for (let i = 0; i < rest.length; i += 1) {
    if (rest[i] === '--project') options.project = rest[++i];
    else if (rest[i] === '--message') options.message = rest[++i];
    else if (rest[i] === '--include') options.include.push(rest[++i]);
    else throw new Error('Unknown argument: ' + rest[i]);
  }
  return options;
}
function findGitDirectory(cwd) {
  let current = path.resolve(cwd);
  while (true) {
    const marker = path.join(current, '.git');
    if (fs.existsSync(marker)) {
      const stat = fs.lstatSync(marker);
      if (stat.isDirectory()) return marker;
      if (stat.isFile()) {
        const match = fs.readFileSync(marker, 'utf8').match(/^gitdir:\s*(.+)$/m);
        if (match) return path.resolve(current, match[1].trim());
      }
      return null;
    }
    const parent = path.dirname(current);
    if (parent === current) return null;
    current = parent;
  }
}
function sanitizeGitMetadata(cwd) {
  if (process.platform !== 'win32') return 0;
  const gitDirectory = findGitDirectory(cwd);
  if (!gitDirectory || !fs.existsSync(gitDirectory) || !fs.statSync(gitDirectory).isDirectory()) return 0;
  let removed = 0;
  const visit = (directory) => {
    for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
      const target = path.join(directory, entry.name);
      if (entry.isDirectory() && !entry.isSymbolicLink()) visit(target);
      else if (entry.isFile() && entry.name.toLowerCase() === 'desktop.ini') {
        fs.rmSync(target, { force: true });
        removed += 1;
      }
    }
  };
  visit(gitDirectory);
  return removed;
}
function git(cwd, args, allowFailure = false) {
  const result = spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8' });
  if (result.status !== 0 && !allowFailure) throw new Error((result.stderr || result.stdout || ('git ' + args.join(' ') + ' failed')).trim());
  return { ok: result.status === 0, stdout: (result.stdout || '').trim(), stderr: (result.stderr || '').trim() };
}
function emit(value, code = 0) { process.stdout.write(JSON.stringify(value) + '\n'); process.exitCode = code; }
function splitZero(value) { return value ? value.split('\0').filter(Boolean) : []; }
function host() { return String(process.env.CODEX_CONTINUITY_HOSTNAME || os.hostname()).toLowerCase(); }
function rootFor(project) { const cwd = path.resolve(project); return path.resolve(git(cwd, ['rev-parse', '--show-toplevel']).stdout); }
function lockPath(root) { return path.join(root, LOCK_NAME); }
function readJson(file) { try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch { return null; } }
function writeJsonAtomic(file, value) { const temp = file + '.tmp-' + process.pid; fs.writeFileSync(temp, JSON.stringify(value, null, 2) + '\n', 'utf8'); fs.renameSync(temp, file); }
function statusText(root) { return git(root, ['status', '--porcelain=v1', '-z']).stdout; }
function sleep(ms) { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms); }
function handoff(root) { const file = path.join(root, 'HANDOFF.md'); return fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : null; }
function remote(root) { return git(root, ['config', '--get', 'remote.origin.url'], true).stdout || null; }
function branch(root) { return git(root, ['branch', '--show-current']).stdout; }
function stable(root) {
  const first = statusText(root);
  sleep(Number(process.env.CODEX_CONTINUITY_STABILITY_MS || 1500));
  return { stable: first === statusText(root), status: first };
}
function syncState(root) {
  const origin = remote(root), current = branch(root);
  if (!origin) return { origin: null, branch: current, ahead: 0, behind: 0 };
  git(root, ['fetch', '--prune', 'origin']);
  sanitizeGitMetadata(root);
  const configured = git(root, ['rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{upstream}'], true).stdout;
  const upstream = configured || ('origin/' + current);
  if (!git(root, ['rev-parse', '--verify', upstream], true).ok) return { origin, branch: current, upstream: null, ahead: 0, behind: 0 };
  const counts = git(root, ['rev-list', '--left-right', '--count', 'HEAD...' + upstream]).stdout.split(/\s+/).map(Number);
  return { origin, branch: current, upstream, ahead: counts[0], behind: counts[1] };
}
function acquire(root, previous) {
  const now = new Date().toISOString();
  const value = { schemaVersion: 1, machine: host(), startedAt: now, heartbeatAt: now };
  if (previous && previous.machine && previous.machine !== value.machine) value.takeoverFrom = { machine: previous.machine, heartbeatAt: previous.heartbeatAt || previous.startedAt || null };
  writeJsonAtomic(lockPath(root), value);
  return value;
}
function commandStart(root) {
  git(root, ['fsck', '--connectivity-only']);
  const check = stable(root), previous = readJson(lockPath(root));
  if (!check.stable) return emit({ action: 'start', root, blocked: true, reason: 'drive-changing', previousLock: previous }, 2);
  if (check.status) return emit({ action: 'start', root, blocked: true, reason: 'dirty-worktree', previousLock: previous, status: check.status, handoff: handoff(root) }, 2);
  const state = syncState(root);
  if (state.ahead > 0 && state.behind > 0) return emit({ action: 'start', root, blocked: true, reason: 'diverged', git: state, previousLock: previous }, 2);
  if (state.behind > 0 && state.ahead === 0) git(root, ['pull', '--ff-only']);
  const lock = acquire(root, previous);
  return emit({ action: 'start', root, blocked: false, takeover: previous && previous.machine && previous.machine !== lock.machine ? previous : null, lock, git: syncState(root), handoff: handoff(root) });
}
function suspiciousPath(name) { return /(^|\/)(\.env(?:\.|$)|auth\.json$|credentials?\.json$|cookies?\.json$|secrets?\.json$|id_rsa$)|\.(?:key|pem|pfx)$/i.test(name); }
function suspiciousContent(text) {
  if (/\b(?:gh[opsu]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{20,}|AKIA[0-9A-Z]{16})\b/.test(text)) return true;
  return /(?:api[_-]?key|token|password|secret)\s*[:=]\s*["'][^"']{12,}["']/i.test(text) && !/(example|placeholder|your[_ -]?)/i.test(text);
}
function isSafeText(name) { const baseName = path.basename(name).toLowerCase(); return SAFE_EXTENSIONS.has(path.extname(baseName)) || SAFE_EXTENSIONS.has(baseName); }
function unsafeFiles(root, names) {
  const unsafe = [];
  for (const name of names) {
    const file = path.join(root, name);
    if (suspiciousPath(name)) { unsafe.push({ name, reason: 'sensitive-name' }); continue; }
    if (!fs.existsSync(file) || !fs.statSync(file).isFile()) continue;
    if (fs.statSync(file).size > MAX_BYTES) { unsafe.push({ name, reason: 'over-20mb' }); continue; }
    if (isSafeText(name) && suspiciousContent(fs.readFileSync(file, 'utf8'))) unsafe.push({ name, reason: 'secret-like-content' });
  }
  return unsafe;
}
function commandStop(root, options) {
  git(root, ['fsck', '--connectivity-only']);
  const tracked = [...new Set([...splitZero(git(root, ['diff', '--name-only', '-z']).stdout), ...splitZero(git(root, ['diff', '--cached', '--name-only', '-z']).stdout)])];
  const untracked = splitZero(git(root, ['ls-files', '--others', '--exclude-standard', '-z']).stdout).filter((name) => name !== LOCK_NAME);
  const approved = new Set(options.include.map((name) => name.replaceAll('\\', '/')));
  const safeNew = untracked.filter((name) => isSafeText(name) || approved.has(name));
  const unreviewed = untracked.filter((name) => !safeNew.includes(name));
  if (unreviewed.length) return emit({ action: 'stop', root, blocked: true, reason: 'unreviewed-files', unreviewed }, 2);
  const unsafe = unsafeFiles(root, [...new Set([...tracked, ...safeNew])]);
  if (unsafe.length) return emit({ action: 'stop', root, blocked: true, reason: 'unsafe-files', unsafe }, 2);
  git(root, ['add', '-u']);
  if (safeNew.length) git(root, ['add', '--', ...safeNew]);
  const staged = splitZero(git(root, ['diff', '--cached', '--name-only', '-z']).stdout);
  if (staged.length) git(root, ['commit', '-m', options.message]);
  if (!remote(root)) return emit({ action: 'stop', root, blocked: true, reason: 'missing-origin', staged }, 2);
  const current = branch(root);
  git(root, ['push', '-u', 'origin', current]);
  sanitizeGitMetadata(root);
  const localHead = git(root, ['rev-parse', 'HEAD']).stdout;
  const remoteHead = git(root, ['ls-remote', 'origin', 'refs/heads/' + current]).stdout.split(/\s+/)[0] || null;
  if (localHead !== remoteHead) return emit({ action: 'stop', root, blocked: true, reason: 'remote-verification-failed', localHead, remoteHead }, 2);
  const lock = readJson(lockPath(root));
  if ((lock && lock.machine === host()) || (lock && lock.takeoverFrom)) fs.rmSync(lockPath(root), { force: true });
  return emit({ action: 'stop', root, blocked: false, staged, committed: Boolean(staged.length), localHead, remoteHead, lockReleased: !fs.existsSync(lockPath(root)) });
}
try {
  const options = parseArgs(process.argv.slice(2));
  if (!['status','start','stop'].includes(options.command)) throw new Error('Usage: continuity.mjs <status|start|stop> [--project PATH]');
  sanitizeGitMetadata(options.project);
  const root = rootFor(options.project);
  if (options.command === 'status') emit({ action: 'status', root, lock: readJson(lockPath(root)), git: syncState(root), dirty: Boolean(statusText(root)), handoff: handoff(root) });
  else if (options.command === 'start') commandStart(root);
  else commandStop(root, options);
} catch (error) {
  process.stderr.write('project-continuity: ' + error.message + '\n');
  process.exitCode = 1;
}