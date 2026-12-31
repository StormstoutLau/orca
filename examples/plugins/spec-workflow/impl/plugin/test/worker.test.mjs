import assert from 'node:assert/strict'
import { mkdtempSync } from 'node:fs'
import { mkdtemp, mkdir, readFile, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'

import activate, { decidePrompt, summarizeStatus } from '../worker/main.mjs'
import { createServiceClient, resolvePython } from '../worker/spec-service-client.mjs'

const TEST_CONFIG = join(mkdtempSync(join(tmpdir(), 'p001-test-config-')), 'config.json')
process.env.SPEC_WORKFLOW_CONFIG = TEST_CONFIG

function fixtureStatus(overrides = {}) {
  return {
    schemaVersion: 1,
    root: 'F:\\Spec_Workflow',
    batchesDir: 'D:\\orca-main\\spec',
    batch: 'P-001',
    batchDir: 'p001-orca-spec-workflow',
    step: 3,
    stepName: 'DESIGN',
    gate: { name: 'dc-validator', status: 'failed', at: new Date().toISOString() },
    strict: true,
    evidenceCount: 3,
    warnings: [],
    updatedAt: new Date().toISOString(),
    ...overrides
  }
}

function createOrca(settings = {}) {
  const state = { commands: {}, panels: {}, hooks: {}, bars: [], posts: [], logs: [], storage: {} }
  const orca = {
    settings: {
      get: async (key) => settings[key],
      set: async (key, value) => (settings[key] = value)
    },
    commands: { register: (id, handler) => (state.commands[id] = handler) },
    panels: {
      handle: (name, handler) => (state.panels[name] = handler),
      post: (name, payload) => state.posts.push([name, payload])
    },
    hooks: { on: (name, handler) => (state.hooks[name] = handler) },
    statusBar: { update: (value) => state.bars.push(value) },
    storage: {
      get: async (key) => state.storage[key],
      set: async (key, value) => (state.storage[key] = value)
    },
    log: (message) => state.logs.push(message)
  }
  return { orca, state }
}

test('decidePrompt denies only strict, failed, fresh', () => {
  const now = Date.now()
  assert.deepEqual(decidePrompt(fixtureStatus(), true, now), {
    deny: 'Spec gate failed: dc-validator'
  })
  assert.equal(
    decidePrompt(
      fixtureStatus({
        gate: { name: 'g', status: 'failed', at: new Date(now - 60000).toISOString() }
      }),
      true,
      now
    ),
    undefined
  )
  assert.equal(
    decidePrompt(
      fixtureStatus({ gate: { name: 'g', status: 'passed', at: new Date(now).toISOString() } }),
      true,
      now
    ),
    undefined
  )
  assert.equal(decidePrompt(fixtureStatus(), false, now), undefined)
})

test('activate wires commands, panel, hooks and status bar', async () => {
  const status = fixtureStatus()
  const appended = []
  const client = {
    status: async () => status,
    gate: async () => ({ gate: 'dc-validator', ok: true, exitCode: 0 }),
    append: async (record) => appended.push(record)
  }
  const { orca, state } = createOrca({ strictGate: true, activeBatch: 'p001-demo' })
  await activate(orca, { clientFactory: () => client })

  assert.equal(state.bars.at(-1).text, 'Spec: P-001 / S3')
  assert.deepEqual(Object.keys(state.commands).sort(), [
    'spec.refresh',
    'spec.runGate',
    'spec.showStatus'
  ])
  assert.equal(await state.panels['spec.status'](), status)
  assert.equal(await state.panels['spec.refresh'](), 'Spec: P-001 / Step 3 / gate failed')
  assert.equal(await state.panels['spec.showStatus'](), 'Spec: P-001 / Step 3 / gate failed')
  assert.equal(await state.panels['spec.runGate'](), 'Gate dc-validator: pass (exit 0)')
  assert.equal(
    await state.panels['spec.configure']({
      specRoot: 'F:\\Spec_Workflow',
      activeBatch: 'p001-demo'
    }),
    'Spec: P-001 / Step 3 / gate failed'
  )
  assert.deepEqual(await state.hooks['agent.prompt.before'](), {
    deny: 'Spec gate failed: dc-validator'
  })
  assert.equal(await state.commands['spec.showStatus'](), 'Spec: P-001 / Step 3 / gate failed')
  assert.equal(await state.commands['spec.refresh'](), 'Spec: P-001 / Step 3 / gate failed')
  assert.equal(state.posts.length > 0, true)

  await state.hooks['agent.tool.after']({
    tool: 'read_file',
    callId: 'c1',
    input: { path: 'DESIGN.md' }
  })
  await new Promise((resolve) => setTimeout(resolve, 20))
  assert.equal(appended.length, 1)
  assert.equal(appended[0].batch, 'P-001')
  assert.deepEqual(appended[0].files, ['DESIGN.md'])
})

test('strict off means prompts pass', async () => {
  const client = {
    status: async () => fixtureStatus(),
    gate: async () => ({}),
    append: async () => ({})
  }
  const { orca, state } = createOrca({ strictGate: false })
  await activate(orca, { clientFactory: () => client })
  assert.equal(await state.hooks['agent.prompt.before'](), undefined)
})

test('spec.configure writes the portable workflow config', async () => {
  const { orca, state } = createOrca({})
  const client = {
    status: async () => fixtureStatus(),
    gate: async () => ({}),
    append: async () => ({})
  }
  await activate(orca, { clientFactory: () => client })
  await state.panels['spec.configure']({
    specRoot: 'F:\\Spec_Workflow',
    batchesDir: 'D:\\orca-main\\spec',
    activeBatch: 'p001-demo',
    strictGate: true
  })
  const written = JSON.parse(await readFile(TEST_CONFIG, 'utf8'))
  assert.deepEqual(written, {
    specRoot: 'F:\\Spec_Workflow',
    batchesDir: 'D:\\orca-main\\spec',
    activeBatch: 'p001-demo',
    strictGate: true
  })
})

test('summarizeStatus handles null', () => {
  assert.equal(summarizeStatus(null), 'Spec: unavailable')
})

test('I-12 discovery chain falls back past a missing explicit interpreter', () => {
  const resolved = resolvePython('no-such-python-xyz')
  assert.ok(resolved)
  assert.equal(resolved.command, 'python')
  assert.ok(resolvePython(''))
})

test('non-JSON python stdout maps to GATE_PARSE_ERROR', async () => {
  const fake = await mkdtemp(join(tmpdir(), 'p001-fakepkg-'))
  await mkdir(join(fake, 'spec_workflow_mcp'), { recursive: true })
  await writeFile(join(fake, 'spec_workflow_mcp', '__main__.py'), 'print("not-json")\n', 'utf8')
  const client = createServiceClient({ pythonPath: 'python', env: { PYTHONPATH: fake } })
  await assert.rejects(client.status(), (error) => error.code === 'GATE_PARSE_ERROR')
})

test('non-zero python exit maps to PYTHON_EXIT_NONZERO', async () => {
  const fake = await mkdtemp(join(tmpdir(), 'p001-failpkg-'))
  await mkdir(join(fake, 'spec_workflow_mcp'), { recursive: true })
  await writeFile(
    join(fake, 'spec_workflow_mcp', '__main__.py'),
    'import sys\nprint("boom", file=sys.stderr)\nsys.exit(3)\n',
    'utf8'
  )
  const client = createServiceClient({ pythonPath: 'python', env: { PYTHONPATH: fake } })
  await assert.rejects(client.status(), (error) => error.code === 'PYTHON_EXIT_NONZERO')
})

test('no interpreter anywhere maps to PYTHON_MISSING', () => {
  const saved = process.env.PATH
  process.env.PATH = ''
  try {
    const client = createServiceClient({ pythonPath: 'no-such-python-xyz' })
    return client.status().then(
      () => assert.fail('expected PYTHON_MISSING'),
      (error) => assert.equal(error.code, 'PYTHON_MISSING')
    )
  } finally {
    process.env.PATH = saved
  }
})

test('hook timeout fails open within the 1500ms budget', async () => {
  let calls = 0
  const client = {
    status: () => {
      calls += 1
      return calls === 1 ? Promise.resolve(fixtureStatus()) : new Promise(() => {})
    },
    gate: async () => ({}),
    append: async () => ({})
  }
  const { orca, state } = createOrca({ strictGate: true })
  await activate(orca, { clientFactory: () => client })
  const realNow = Date.now
  Date.now = () => realNow() + 6000
  const started = performance.now()
  let decision
  try {
    decision = await state.hooks['agent.prompt.before']()
  } finally {
    Date.now = realNow
  }
  const elapsed = performance.now() - started
  assert.equal(decision, undefined)
  assert.ok(elapsed >= 1400 && elapsed < 2500, `elapsed=${elapsed}`)
})

test('hook cache hit stays under 50ms', async () => {
  const client = {
    status: async () => fixtureStatus(),
    gate: async () => ({}),
    append: async () => ({})
  }
  const { orca, state } = createOrca({ strictGate: true })
  await activate(orca, { clientFactory: () => client })
  const started = performance.now()
  const decision = await state.hooks['agent.prompt.before']()
  const elapsed = performance.now() - started
  assert.deepEqual(decision, { deny: 'Spec gate failed: dc-validator' })
  assert.ok(elapsed < 50, `elapsed=${elapsed}`)
})
