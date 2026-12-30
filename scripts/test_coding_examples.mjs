// Deterministic behavior and exact documentation regression checks. No network,
// provider, third-party runner, or executing arbitrary Markdown source.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const root = fileURLToPath(new URL('../', import.meta.url));
const names = ['code-simplification', 'frontend-ui-engineering', 'test-driven-development'];
const paths = {
  'code-simplification': 'software-engineering',
  'frontend-ui-engineering': 'design',
  'test-driven-development': 'software-engineering',
};

function text(directory) {
  return readFileSync(join(directory, 'SKILL.md'), 'utf8');
}

test('corrected examples appear byte-for-byte in generated and clean installed skills', () => {
  const workspace = mkdtempSync(join(tmpdir(), 'skills-coding-examples-'));
  try {
    const install = spawnSync('python', [join(root, 'scripts/install_skills.py'), '--agent', 'codex',
      '--workspace', workspace, ...names.flatMap(n => ['--skill', n])], { encoding: 'utf8' });
    assert.equal(install.status, 0, install.stderr || install.stdout);
    for (const name of names) {
      const canonical = text(join(root, 'skills/software-dev', name));
      const generated = text(join(root, 'marketplace-suites', paths[name], 'skills', name));
      const installed = text(join(workspace, '.agents/skills', name));
      assert.equal(generated, canonical, name + ' generated drift');
      assert.equal(installed, canonical, name + ' installed drift');
      assert.match(canonical, /version: "2\.0\.2"/);
    }
    const simplify = text(join(root, 'skills/software-dev', names[0]));
    assert.match(simplify, /\/\/ After \(keep async:[^\n]+\)\nasync function getUser\(id: string\): Promise<User> \{\n  return userService\.findById\(id\);/);
    const frontend = text(join(root, 'skills/software-dev', names[1]));
    assert.match(frontend, /\(old\?: Task\[\]\) =>\s*old\?\.map/);
    assert.match(frontend, /onSettled: \(\) => queryClient\.invalidateQueries/);
    const tdd = text(join(root, 'skills/software-dev', names[2]));
    assert.match(tdd, /await expect\(createTask\(input\)\)\.rejects\.toThrow/);
    assert.match(tdd, /const task = await createTask\(input\)/);
    assert.match(tdd, /const task = await createTask\(\{/);
    assert.doesNotMatch(tdd, /expect\(\(\) => createTask\(/);
    assert.doesNotMatch(tdd, /const task = createTask\(/);
  } finally {
    rmSync(workspace, { recursive: true, force: true });
  }
});

test('retaining async preserves synchronous throw as rejected Promise and fulfillment', async () => {
  const error = new Error('synchronous service error');
  const rejectingService = { findById() { throw error; } };
  const before = async () => await rejectingService.findById('1');
  const after = async () => rejectingService.findById('1');
  const invalid = () => rejectingService.findById('1');
  assert.throws(invalid, error);
  await assert.rejects(before(), error);
  await assert.rejects(after(), error);
  const service = { findById: id => Promise.resolve({ id }) };
  assert.deepEqual(await (async () => service.findById('1'))(), { id: '1' });
});

test('optimistic updater preserves missing cache and toggles only matched loaded task', () => {
  const update = (old, taskId) => old?.map(t => t.id === taskId ? { ...t, done: !t.done } : t);
  assert.equal(update(undefined, '1'), undefined);
  assert.deepEqual(update([], '1'), []);
  const old = [{ id: '1', done: false }, { id: '2', done: true }];
  assert.deepEqual(update(old, '1'), [{ id: '1', done: true }, { id: '2', done: true }]);
  assert.deepEqual(old, [{ id: '1', done: false }, { id: '2', done: true }]);
});

test('async assertions await rejection and use resolved values', async () => {
  async function createTask({ title }) {
    title = title.trim();
    if (!title) throw new Error('Title is required');
    if (title.length > 255) throw new Error('Title too long');
    return { title };
  }
  await assert.rejects(createTask({ title: '' }), /Title is required/);
  assert.equal((await createTask({ title: '  hello  ' })).title, 'hello');
  await assert.rejects(createTask({ title: 'a'.repeat(256) }), /Title too long/);
});
