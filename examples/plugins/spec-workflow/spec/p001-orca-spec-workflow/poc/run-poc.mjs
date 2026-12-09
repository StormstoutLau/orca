import { existsSync, readFileSync } from 'node:fs'
import { fork, spawn } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import readline from 'node:readline'

const here = dirname(fileURLToPath(import.meta.url))
const results = []
const check = (name, ok, detail = '') => results.push({ name, ok: Boolean(ok), detail })

function versionAtLeast(range, floor) {
  const match = /^>=\s*(\d+)\.(\d+)\.(\d+)$/.exec(String(range))
  if (!match) return false
  const have = match.slice(1).map(Number)
  const want = floor.split('.').map(Number)
  for (let i = 0; i < 3; i += 1) {
    if (have[i] > want[i]) return true
    if (have[i] < want[i]) return false
  }
  return true
}

function loadManifest() {
  const path = join(here, 'orca-plugin.json')
  try {
    return { path, manifest: JSON.parse(readFileSync(path, 'utf8')) }
  } catch (error) {
    return { path, manifest: null, error: String(error) }
  }
}

function validateManifest(manifest) {
  check('manifest.parse', Boolean(manifest))
  if (!manifest) return
  const contributes = manifest.contributes ?? {}
  check('manifest.version2', manifest.manifestVersion === 2)
  check('manifest.execution', manifest.execution === 'trusted-worker')
  check(
    'manifest.engines.orca >= 1.4.276',
    versionAtLeast(manifest.engines?.orca, '1.4.276'),
    String(manifest.engines?.orca)
  )
  check('manifest.main.exists', Boolean(manifest.main && existsSync(join(here, manifest.main))))
  check(
    'manifest.panel.entry.exists',
    (contributes.panels ?? []).every((panel) => panel.entry && existsSync(join(here, panel.entry)))
  )

  const commands = contributes.commands ?? []
  const ids = commands.map((command) => command.id)
  check('commands.unique', new Set(ids).size === ids.length)
  const statusItems = contributes.statusBarItems ?? []
  check(
    'statusBar.command.exists',
    statusItems.every((item) => !item.command || ids.includes(item.command))
  )

  const allowedHooks = new Set([
    'terminal.send',
    'workspace.create.before',
    'workspace.create.after',
    'agent.launch.before',
    'agent.prompt.before',
    'agent.tool.before',
    'agent.tool.after',
    'editor.save.before'
  ])
  check(
    'hooks.allowed',
    (contributes.hooks ?? []).every((hook) => allowedHooks.has(hook.event))
  )

  const servers = contributes.mcpServers ?? []
  check(
    'mcpServers.shape',
    servers.every(
      (server) =>
        /^[A-Za-z0-9_-]{1,64}$/.test(server.name ?? '') &&
        ((server.url && !server.command) || (server.command && !server.url)) &&
        (!server.args || Array.isArray(server.args))
    )
  )
  check('skills.reserved', !contributes.skills || contributes.skills.length === 0)
}

function runWorker(extraEnv) {
  return new Promise((resolve) => {
    const child = fork(join(here, 'worker/run-with-mock.mjs'), [], {
      cwd: here,
      env: { ...process.env, ...extraEnv },
      stdio: ['ignore', 'pipe', 'pipe', 'ipc']
    })
    let stdout = ''
    let stderr = ''
    child.stdout.on('data', (data) => (stdout += data))
    child.stderr.on('data', (data) => (stderr += data))
    const timer = setTimeout(() => child.kill(), 15000)
    child.on('exit', (code) => {
      clearTimeout(timer)
      resolve({ code, stdout, stderr })
    })
  })
}

function lastJsonLine(text) {
  const lines = text.trim().split(/\r?\n/).filter(Boolean)
  for (let i = lines.length - 1; i >= 0; i -= 1) {
    if (lines[i].startsWith('{')) {
      try {
        return JSON.parse(lines[i])
      } catch {
        // keep looking
      }
    }
  }
  return null
}

async function runMcp() {
  return new Promise((resolve) => {
    const child = spawn('python', [join(here, 'worker/mcp_server.py')], {
      cwd: here,
      env: { ...process.env, SPEC_POC_ENV: 'ok' },
      stdio: ['pipe', 'pipe', 'pipe']
    })
    const responses = []
    const lines = readline.createInterface({ input: child.stdout })
    lines.on('line', (line) => {
      try {
        responses.push(JSON.parse(line))
      } catch {
        // ignore non-JSON
      }
    })
    const send = (message) => child.stdin.write(JSON.stringify(message) + '\n')
    send({
      jsonrpc: '2.0',
      id: 1,
      method: 'initialize',
      params: {
        protocolVersion: '2025-06-18',
        capabilities: {},
        clientInfo: { name: 'poc', version: '0.1.0' }
      }
    })
    send({ jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} })
    setTimeout(() => {
      child.kill()
      resolve(responses)
    }, 2500)
  })
}

const { manifest } = loadManifest()
validateManifest(manifest)

const allow = await runWorker({ SPEC_GATE_FAIL: '0' })
const allowPayload = lastJsonLine(allow.stdout)
check('worker.exit.allow', allow.code === 0, allow.stderr.trim())
check('worker.python', Boolean(allowPayload?.logs?.some((line) => line.includes('poc-python-ok'))))
check('worker.commands', allowPayload?.commands?.includes('spec.status'))
check('worker.hooks', allowPayload?.hooks?.includes('agent.prompt.before'))
check('worker.allow.notDenied', allowPayload?.denied == null)

const deny = await runWorker({ SPEC_GATE_FAIL: '1' })
const denyPayload = lastJsonLine(deny.stdout)
check('worker.exit.deny', deny.code === 0, deny.stderr.trim())
check(
  'worker.deny.reason',
  typeof denyPayload?.denied?.deny === 'string' && denyPayload.denied.deny.length > 0
)

const mcp = await runMcp()
const init = mcp.find((message) => message.id === 1)
const tools = mcp.find((message) => message.id === 2)
check('mcp.initialize', init?.result?.serverInfo?.name === 'spec-workflow-poc')
check('mcp.env', init?.result?.serverInfo?.env === 'ok')
check(
  'mcp.tools',
  Array.isArray(tools?.result?.tools) &&
    tools.result.tools.some((tool) => tool.name === 'spec_status') &&
    tools.result.tools.some((tool) => tool.name === 'spec_gate')
)

const ok = results.every((result) => result.ok)
console.log(
  JSON.stringify(
    {
      ok,
      scope: 'partial PoC: host Node fork + Python + MCP stdio; not an Orca app load',
      results,
      worker: { allow: allowPayload, deny: denyPayload },
      mcp
    },
    null,
    2
  )
)
process.exit(ok ? 0 : 1)
