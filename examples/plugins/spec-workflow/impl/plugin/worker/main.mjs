import { mkdir, writeFile } from 'node:fs/promises'
import { homedir } from 'node:os'
import { dirname, join } from 'node:path'

import { createServiceClient } from './spec-service-client.mjs'

const DEFAULTS = {
  specRoot: '',
  batchesDir: '',
  pythonPath: 'python',
  activeBatch: '',
  strictGate: false,
  gateTimeoutMs: 120000
}

async function readSettings(orca) {
  const settings = { ...DEFAULTS }
  for (const key of Object.keys(DEFAULTS)) {
    const value = await orca.settings.get(key)
    if (value !== undefined && value !== null && value !== '') {
      settings[key] = value
    }
  }
  settings.strictGate = settings.strictGate === true
  settings.gateTimeoutMs = Number(settings.gateTimeoutMs) || DEFAULTS.gateTimeoutMs
  return settings
}

function workflowConfigPath() {
  if (process.env.SPEC_WORKFLOW_CONFIG) {
    return process.env.SPEC_WORKFLOW_CONFIG
  }
  if (process.platform === 'win32') {
    const base = process.env.APPDATA ?? join(homedir(), 'AppData', 'Roaming')
    return join(base, 'orca-spec-workflow', 'config.json')
  }
  const base = process.env.XDG_CONFIG_HOME ?? join(homedir(), '.config')
  return join(base, 'orca-spec-workflow', 'config.json')
}

async function writeWorkflowConfig(settings) {
  const path = workflowConfigPath()
  await mkdir(dirname(path), { recursive: true })
  await writeFile(
    path,
    `${JSON.stringify(
      {
        specRoot: settings.specRoot,
        batchesDir: settings.batchesDir,
        activeBatch: settings.activeBatch,
        strictGate: settings.strictGate
      },
      null,
      2
    )}\n`,
    'utf8'
  )
}

export function summarizeStatus(status) {
  if (!status) {
    return 'Spec: unavailable'
  }
  const gate = status.gate?.status ?? 'pending'
  return `Spec: ${status.batch} / Step ${status.step} / gate ${gate}`
}

export function decidePrompt(status, strictGate, now = Date.now()) {
  if (!strictGate || !status || status.gate?.status !== 'failed') {
    return undefined
  }
  const at = Date.parse(status.gate.at ?? '')
  if (!Number.isFinite(at) || now - at > 30000) {
    return undefined
  }
  return { deny: `Spec gate failed: ${status.gate.name ?? 'gate'}` }
}

function withTimeout(promise, ms) {
  let timer
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(
      () => reject(Object.assign(new Error('timeout'), { code: 'HOOK_TIMEOUT' })),
      ms
    )
  })
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer))
}

function updateBar(orca, status) {
  const bar = orca.statusBar
  if (!bar || typeof bar.update !== 'function') {
    return
  }
  const gate = status?.gate?.status ?? 'pending'
  const tone = gate === 'failed' ? 'danger' : gate === 'passed' ? 'success' : 'neutral'
  const text = status ? `Spec: ${status.batch} / S${status.step}` : 'Spec: —'
  bar.update({
    id: 'spec-step',
    text,
    tone,
    tooltip: status ? summarizeStatus(status) : 'Spec Workflow not configured'
  })
}

export default async function activate(orca, deps = {}) {
  const settings = await readSettings(orca)
  let client = deps.clientFactory ? deps.clientFactory(settings) : createServiceClient(settings)
  let cache = { status: null, at: 0 }

  if (settings.specRoot) {
    try {
      await writeWorkflowConfig(settings)
    } catch (error) {
      orca.log(`spec.config.write_failed ${error?.code ?? error}`)
    }
  }

  const fresh = () => cache.status !== null && Date.now() - cache.at < 5000

  async function getStatus(force = false) {
    if (!force && fresh()) {
      return cache.status
    }
    const status = await client.status(settings.activeBatch || null)
    cache = { status, at: Date.now() }
    return status
  }

  async function refresh() {
    const status = await getStatus(true)
    updateBar(orca, status)
    try {
      orca.panels.post?.('spec.updated', status)
    } catch {
      orca.log('spec.panel.post skipped')
    }
    return status
  }

  async function commandRefresh() {
    return summarizeStatus(await refresh())
  }

  async function commandRunGate() {
    const result = await client.gate('dc-validator', settings.activeBatch || null)
    await refresh()
    return `Gate ${result.gate}: ${result.ok ? 'pass' : 'fail'} (exit ${result.exitCode})`
  }

  async function commandShowStatus() {
    return summarizeStatus(await getStatus(false))
  }

  orca.commands.register('spec.refresh', commandRefresh)
  orca.commands.register('spec.runGate', commandRunGate)
  orca.commands.register('spec.showStatus', commandShowStatus)

  orca.panels.handle('spec.status', async () => getStatus(false))
  orca.panels.handle('spec.configure', async (input = {}) => {
    const keys = [
      'specRoot',
      'batchesDir',
      'pythonPath',
      'activeBatch',
      'strictGate',
      'gateTimeoutMs'
    ]
    for (const key of keys) {
      if (input[key] !== undefined) {
        await orca.settings.set(key, input[key])
      }
    }
    Object.assign(settings, await readSettings(orca))
    await writeWorkflowConfig(settings)
    client = deps.clientFactory ? deps.clientFactory(settings) : createServiceClient(settings)
    cache = { status: null, at: 0 }
    return summarizeStatus(await refresh())
  })
  orca.panels.handle('spec.refresh', commandRefresh)
  orca.panels.handle('spec.runGate', commandRunGate)
  orca.panels.handle('spec.showStatus', commandShowStatus)

  orca.hooks.on('agent.prompt.before', async () => {
    if (!settings.strictGate) {
      return undefined
    }
    try {
      const status = await withTimeout(getStatus(false), 1500)
      return decidePrompt(status, true)
    } catch (error) {
      orca.log(`spec.hook.prompt ${error?.code ?? error}`)
      return undefined
    }
  })

  orca.hooks.on('agent.tool.after', async (event) => {
    const status = cache.status
    const record = {
      batch: status?.batch ?? settings.activeBatch ?? 'unknown',
      step: status?.step ?? 0,
      kind: 'tool.after',
      tool: event.tool ?? 'unknown',
      status: event.output === undefined ? 'unknown' : 'ok',
      summary: `${event.tool ?? 'tool'} ${event.callId ?? ''}`.trim(),
      files: typeof event.input?.path === 'string' ? [event.input.path] : []
    }
    void client.append(record, settings.activeBatch || null).catch(async (error) => {
      orca.log(`spec.evidence.failed ${error?.code ?? error}`)
      try {
        const stored = (await orca.storage.get('evidenceFallback')) ?? []
        const next = [...stored, record].slice(-20)
        await orca.storage.set('evidenceFallback', next)
      } catch {
        orca.log('spec.evidence.fallback_failed')
      }
    })
  })

  try {
    const status = await getStatus(true)
    updateBar(orca, status)
  } catch (error) {
    orca.log(`spec.activate ${error?.code ?? error}`)
    updateBar(orca, null)
  }
}
