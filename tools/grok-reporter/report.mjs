#!/usr/bin/env node
// Progress bot entry point: reads git, asks Grok for a short summary, delivers the report.
// Usage: node tools/grok-reporter/report.mjs [--dry-run] [--hours N] [--no-ai]
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import * as L from './lib.mjs';

const WORKFLOW_FILE = 'grok-progress-bot.yml';
const LOG_FORMAT = '--format=%x1e%H%x1f%an%x1f%at%x1f%s%x1f%b%x1f';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---------- git ----------

export function makeGit(cwd) {
  return (args, { ok = false } = {}) => {
    const r = spawnSync('git', ['-c', 'core.quotepath=off', '-c', 'core.pager=cat', ...args], {
      cwd,
      encoding: 'utf8',
      maxBuffer: 512 * 1024 * 1024,
      env: { ...process.env, GIT_TERMINAL_PROMPT: '0' },
    });
    if (r.error) throw new Error(`git could not run: ${r.error.message}`);
    if (r.status !== 0 && !ok) throw new Error(`git ${args[0]} failed: ${(r.stderr || '').trim().slice(0, 300)}`);
    return { status: r.status, out: r.stdout || '', err: r.stderr || '' };
  };
}

export const gitLog = (git, args) =>
  L.parseLog(git(['log', LOG_FORMAT, '--numstat', '--no-renames', ...args]).out);

export function resolveDefault(git, payload) {
  let name = payload?.repository?.default_branch;
  if (!name) {
    const r = git(['symbolic-ref', '-q', '--short', 'refs/remotes/origin/HEAD'], { ok: true });
    name = r.status === 0 && r.out.trim() ? r.out.trim().replace(/^origin\//, '') : 'main';
  }
  const ref = [`origin/${name}`, name].find(
    (x) => git(['rev-parse', '--verify', '-q', `${x}^{commit}`], { ok: true }).status === 0,
  );
  return { name, ref: ref || null };
}

export const listAgentRefs = (git) =>
  git(['for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/agent/'], { ok: true })
    .out.split('\n').map((s) => s.trim()).filter(Boolean);

// Returns prev if its commit exists locally (fetching it once if needed), else null.
export function ensureCommit(git, sha) {
  if (L.isZeroSha(sha)) return null;
  const has = () => git(['cat-file', '-e', `${sha}^{commit}`], { ok: true }).status === 0;
  if (has()) return sha;
  git(['fetch', '--no-tags', 'origin', sha], { ok: true });
  return has() ? sha : null;
}

export function selectPushCommits(git, { head, prev, isAgent, defaultRef }) {
  const excl = isAgent && defaultRef ? [`^${defaultRef}`] : [];
  if (prev) {
    // --cherry-pick drops commits whose patch already exists on the other side, so a rebase is not re-reported.
    return gitLog(git, ['--cherry-pick', '--right-only', '--no-merges', `${prev}...${head}`, ...excl]);
  }
  if (isAgent && defaultRef) return gitLog(git, ['--no-merges', head, ...excl]);
  return gitLog(git, ['--no-merges', '-n', '20', head]);
}

export function selectSummaryCommits(git, { hours, refs, now = Date.now() }) {
  const since = new Date(now - hours * 3600e3).toISOString();
  return L.dedupeCommits(gitLog(git, [`--since=${since}`, '--no-merges', ...refs]));
}

const filesVs = (git, defaultRef, ref) =>
  new Map(
    L.parseNumstat(git(['diff', '--numstat', '--no-renames', `${defaultRef}...${ref}`], { ok: true }).out).map(
      (f) => [f.path, f.binary],
    ),
  );

// Returns conflicted paths, or null when the merge is clean (or merge-tree is unavailable).
export function mergeConflicts(git, defaultRef, ref) {
  const r = git(['merge-tree', '--write-tree', '--name-only', '--no-messages', defaultRef, ref], { ok: true });
  return r.status === 1 ? L.parseMergeTreeConflicts(r.out) : null;
}

export function computeRisks(git, { mode, defaultRef, defaultName, head, branch, isAgent, commits, agentRefs, hours, now = Date.now() }) {
  const short = (r) => r.replace(/^origin\//, '');
  const conflicts = [];
  const branchFiles = new Map();
  let unattributed = [];
  let focus = null;
  if (mode === 'push') {
    if (!isAgent || !defaultRef) return [];
    focus = branch;
    const f = mergeConflicts(git, defaultRef, head);
    if (f) conflicts.push({ branch, files: f });
    branchFiles.set(branch, filesVs(git, defaultRef, head));
    for (const r of agentRefs.filter((x) => short(x) !== branch)) branchFiles.set(short(r), filesVs(git, defaultRef, r));
    unattributed = commits.filter((c) => !L.attribution(c));
  } else {
    if (!defaultRef) return [];
    const since = new Date(now - hours * 3600e3).toISOString();
    const seen = new Set();
    for (const r of agentRefs) {
      const f = mergeConflicts(git, defaultRef, r);
      if (f) conflicts.push({ branch: short(r), files: f });
      branchFiles.set(short(r), filesVs(git, defaultRef, r));
      for (const c of gitLog(git, [`--since=${since}`, '--no-merges', `${defaultRef}..${r}`])) {
        if (!L.attribution(c) && !seen.has(c.sha)) {
          seen.add(c.sha);
          unattributed.push(c);
        }
      }
    }
  }
  return L.formatRisks({ defaultName, conflicts, overlaps: L.findOverlaps(branchFiles, focus), unattributed });
}

// ---------- network ----------

const errCode = (e) => (e?.name === 'TimeoutError' ? 'timeout' : e?.cause?.code || e?.name || 'error');

export async function callGrok({ baseUrl, key, model, messages, fetchImpl = fetch, timeoutMs = 60000, retryDelayMs = 2000 }) {
  const url = `${baseUrl.replace(/\/+$/, '')}/chat/completions`;
  for (let attempt = 0; attempt < 2; attempt++) {
    let res;
    try {
      res = await fetchImpl(url, {
        method: 'POST',
        headers: { 'content-type': 'application/json', authorization: `Bearer ${key}` },
        body: JSON.stringify({ model, messages }),
        signal: AbortSignal.timeout(timeoutMs),
      });
    } catch (e) {
      throw new Error(`request failed (${errCode(e)})`);
    }
    if (res.ok) {
      const data = await res.json().catch(() => null);
      const text = data?.choices?.[0]?.message?.content;
      if (typeof text !== 'string' || !text.trim()) throw new Error('empty response');
      return L.truncate(text.trim(), 2000);
    }
    if ((res.status === 429 || res.status >= 500) && attempt === 0) {
      await sleep(retryDelayMs);
      continue;
    }
    throw new Error(`HTTP ${res.status}`);
  }
}

async function postJson(url, payload, what, fetchImpl = fetch) {
  let res;
  try {
    res = await fetchImpl(url, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(30000),
    });
  } catch (e) {
    throw new Error(`${what} request failed (${errCode(e)})`);
  }
  if (!res.ok) throw new Error(`${what} returned HTTP ${res.status}`);
}

const ghHeaders = (token) => ({
  authorization: `Bearer ${token}`,
  accept: 'application/vnd.github+json',
  'x-github-api-version': '2022-11-28',
  'user-agent': 'grok-progress-bot',
});

// The Git work between two requests can take minutes. GitHub closes the idle connection in that time, and the next
// request is written into a dead socket. Asking again opens a new one. A POST is repeated only when it cannot have arrived.
const DROPPED = ['EPIPE', 'ECONNRESET', 'UND_ERR_SOCKET', 'EAI_AGAIN', 'timeout'];

async function gh(api, token, method, route, body, retryDelayMs = 2000) {
  let res;
  for (let attempt = 0; !res; attempt++) {
    try {
      res = await fetch(`${api}${route}`, {
        method,
        headers: { ...ghHeaders(token), ...(body ? { 'content-type': 'application/json' } : {}) },
        body: body ? JSON.stringify(body) : undefined,
        signal: AbortSignal.timeout(30000),
      });
    } catch (e) {
      const code = errCode(e);
      const again = method === 'POST' ? code === 'EPIPE' : DROPPED.includes(code);
      if (!again || attempt === 3) throw new Error(`GitHub API request failed (${code})`);
      await sleep(retryDelayMs * attempt);
    }
  }
  if (!res.ok) throw new Error(`GitHub API ${method} ${route.split('?')[0]} returned HTTP ${res.status}`);
  return res.json();
}

export async function latestSuccessfulSha({ api, token, repo, branch }) {
  const q = `branch=${encodeURIComponent(branch)}&event=push&status=success&per_page=1`;
  const data = await gh(api, token, 'GET', `/repos/${repo}/actions/workflows/${WORKFLOW_FILE}/runs?${q}`);
  return data.workflow_runs?.[0]?.head_sha || null;
}

export async function upsertIssueEntry({ api, token, repo, runId, title, markdown, issueTitle = L.ISSUE_TITLE }) {
  const entry = { runId, title, markdown };
  let issue = null;
  for (let page = 1; page <= 5 && !issue; page++) {
    const list = await gh(api, token, 'GET', `/repos/${repo}/issues?state=open&per_page=100&page=${page}`);
    issue = list.find((i) => !i.pull_request && i.title === issueTitle) || null;
    if (list.length < 100) break;
  }
  if (!issue) {
    await gh(api, token, 'POST', `/repos/${repo}/issues`, { title: issueTitle, body: L.rollIssueBody('', entry) });
    return;
  }
  let current = issue;
  for (let attempt = 0; attempt < 3; attempt++) {
    await gh(api, token, 'PATCH', `/repos/${repo}/issues/${issue.number}`, { body: L.rollIssueBody(current.body || '', entry) });
    // Another run may have written between our read and write; verify our entry survived.
    current = await gh(api, token, 'GET', `/repos/${repo}/issues/${issue.number}`);
    if (L.hasRun(current.body, runId)) return;
  }
  throw new Error('Issue update was overwritten by concurrent runs 3 times');
}

// ---------- main ----------

export function parseArgs(argv) {
  const a = { dryRun: false, hours: null, noAi: false };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--dry-run') a.dryRun = true;
    else if (argv[i] === '--no-ai') a.noAi = true;
    else if (argv[i] === '--hours') a.hours = argv[++i];
    else if (argv[i].startsWith('--hours=')) a.hours = argv[i].slice(8);
    else throw new Error(`Unknown argument: ${argv[i]}`);
  }
  return a;
}

const parseHours = (v) => {
  const n = Number(v);
  return Number.isFinite(n) && n > 0 ? Math.min(n, 24 * 31) : 24;
};

function repoName(git, env, cwd) {
  if (env.GITHUB_REPOSITORY) return env.GITHUB_REPOSITORY;
  const url = git(['config', '--get', 'remote.origin.url'], { ok: true }).out.trim().replace(/\.git$/, '');
  const parts = url.split(/[/:]/).filter(Boolean);
  return parts.length >= 2 ? parts.slice(-2).join('/') : path.basename(cwd);
}

export async function run({ argv = process.argv.slice(2), env = process.env, cwd = process.cwd(), log = console.log } = {}) {
  const args = parseArgs(argv);
  const git = makeGit(cwd);
  const eventName = L.envValue(env, 'GITHUB_EVENT_NAME');
  let payload = {};
  if (env.GITHUB_EVENT_PATH) {
    try {
      payload = JSON.parse(fs.readFileSync(env.GITHUB_EVENT_PATH, 'utf8'));
    } catch {
      /* the payload is optional */
    }
  }
  const summaryMode = args.hours !== null || eventName === 'schedule' || eventName === 'workflow_dispatch';
  const mode = summaryMode ? 'summary' : 'push';
  const dry = args.dryRun;

  if (mode === 'push' && eventName === 'push' && (payload.deleted === true || L.isZeroSha(payload.after || env.GITHUB_SHA))) {
    log('Branch deletion; nothing to report.');
    return 0;
  }

  const repo = repoName(git, env, cwd);
  const server = L.envValue(env, 'GITHUB_SERVER_URL', 'https://github.com');
  const repoUrl = `${server}/${repo}`;
  const api = L.envValue(env, 'GITHUB_API_URL', 'https://api.github.com');
  const token = L.envValue(env, 'GITHUB_TOKEN');
  const { name: defaultName, ref: defaultRef } = resolveDefault(git, payload);
  const agentRefs = listAgentRefs(git);
  // The test-only override can never apply on a real runner.
  const allowLocalHttp = env.GROK_REPORTER_ALLOW_LOCAL_HTTP === '1' && env.GITHUB_ACTIONS !== 'true';

  let commits;
  let scope;
  let title;
  let link;
  let hours = 24;
  let head = null;
  let branch = null;
  let isAgent = false;

  if (mode === 'summary') {
    hours = parseHours(args.hours ?? L.envValue(env, 'REPORT_HOURS', '24'));
    const refs = [defaultRef, ...agentRefs].filter(Boolean);
    if (!refs.length) throw new Error('No branches found to summarise.');
    commits = selectSummaryCommits(git, { hours, refs });
    scope = `last ${hours}h on \`${defaultName}\` and agent branches`;
    title = `${repo}: last ${hours}h`;
    link = repoUrl;
  } else {
    head = eventName === 'push' ? env.GITHUB_SHA : git(['rev-parse', 'HEAD']).out.trim();
    branch = L.envValue(env, 'GITHUB_REF_NAME') || git(['rev-parse', '--abbrev-ref', 'HEAD']).out.trim();
    isAgent = branch.startsWith('agent/');
    let prev = null;
    if (eventName === 'push') {
      if (token && env.GITHUB_REPOSITORY) {
        try {
          prev = await latestSuccessfulSha({ api, token, repo, branch });
        } catch (e) {
          log(`::warning::Could not look up the last successful run (${e.message}); using the push's before-sha.`);
        }
      }
      prev ||= L.isZeroSha(payload.before) ? null : payload.before;
      prev = prev ? ensureCommit(git, prev) : null;
    }
    commits = selectPushCommits(git, { head, prev, isAgent, defaultRef });
    scope = `branch \`${branch}\``;
    title = `${repo}: ${branch}`;
    const enc = encodeURI(branch);
    link = prev ? `${repoUrl}/compare/${prev}...${head}` : isAgent ? `${repoUrl}/compare/${encodeURI(defaultName)}...${enc}` : `${repoUrl}/commits/${enc}`;
  }

  if (!commits.length) {
    log(mode === 'summary' ? `No commits in the last ${hours}h.` : `No new commits on ${branch}.`);
    return 0;
  }

  // Resolve the destination first so a bad config fails before we spend a Grok call.
  let kind = null;
  let targetError = null;
  const webhookUrl = L.envValue(env, 'REPORT_WEBHOOK_URL');
  if (!dry && webhookUrl) {
    try {
      kind = L.detectWebhookKind(webhookUrl, { override: L.envValue(env, 'REPORT_WEBHOOK_KIND'), allowLocalHttp });
    } catch (e) {
      targetError = e;
    }
  }

  let risks = [];
  try {
    risks = computeRisks(git, { mode, defaultRef, defaultName, head, branch, isAgent, commits, agentRefs, hours });
  } catch (e) {
    log(`::warning::Risk checks failed (${e.message}).`);
  }

  let aiText = null;
  let note = '';
  const key = L.envValue(env, 'XAI_API_KEY');
  if (args.noAi) {
    note = 'Grok summary skipped (--no-ai); showing commit subjects.';
  } else if (!key) {
    note = 'Grok summary unavailable (XAI_API_KEY is not set); showing commit subjects.';
    log(`::warning::${note}`);
  } else {
    try {
      const baseUrl = L.envValue(env, 'XAI_BASE_URL', 'https://api.x.ai/v1');
      if (!/^https:\/\//i.test(baseUrl) && !(allowLocalHttp && /^http:\/\/127\.0\.0\.1[:/]/.test(baseUrl))) {
        throw new Error('XAI_BASE_URL must be https');
      }
      aiText = await callGrok({
        baseUrl,
        key,
        model: L.envValue(env, 'GROK_MODEL', 'grok-4.3'),
        messages: L.buildMessages({ repo, scope: scope.replace(/`/g, ''), commits }),
      });
    } catch (e) {
      note = `Grok summary unavailable (${e.message}); showing commit subjects.`;
      log(`::warning::${note}`);
    }
  }

  const report = L.renderReport({ title, scope, commits, link, aiText, note, risks });
  if (dry) {
    log(`${report.title}\n\n${report.markdown}`);
    return 0;
  }
  log(`${report.title}: ${commits.length} commit(s)`);

  const stepSummary = L.envValue(env, 'GITHUB_STEP_SUMMARY');
  if (stepSummary) {
    try {
      fs.appendFileSync(stepSummary, `## ${report.title}\n\n${report.markdown}\n\n`);
    } catch (e) {
      log(`::warning::Could not write the job summary (${e.code || e.name}).`);
    }
  }

  try {
    if (targetError) throw targetError;
    if (webhookUrl) {
      await postJson(webhookUrl, L.formatPayload(kind, report), 'Webhook');
      log(`Delivered to ${kind} webhook.`);
    } else if (env.REPORT_TO_ISSUE === 'true') {
      if (!token || !env.GITHUB_REPOSITORY) throw new Error('REPORT_TO_ISSUE needs GITHUB_TOKEN and GITHUB_REPOSITORY.');
      await upsertIssueEntry({ api, token, repo, runId: L.envValue(env, 'GITHUB_RUN_ID', `local-${Date.now()}`), ...report });
      log(`Updated the "${L.ISSUE_TITLE}" issue.`);
    } else {
      log('No webhook or issue target configured; job summary only.');
    }
  } catch (e) {
    // Non-zero exit means the next run's range will cover these commits again.
    log(`::error::Delivery failed: ${e.message}`);
    return 1;
  }
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  run().then(
    (code) => {
      process.exitCode = code;
    },
    (e) => {
      console.log(`::error::${e.message}`);
      process.exitCode = 1;
    },
  );
}
