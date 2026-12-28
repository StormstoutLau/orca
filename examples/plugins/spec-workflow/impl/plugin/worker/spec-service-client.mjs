import { spawn, spawnSync } from 'node:child_process'

const MAX_OUTPUT = 2 * 1024 * 1024
const TAIL = 8 * 1024

export class ServiceError extends Error {
  constructor(code, message, detail = {}) {
    super(message)
    this.name = 'ServiceError'
    this.code = code
    this.detail = detail
  }
}

function tail(text) {
  return text.length <= TAIL ? text : text.slice(-TAIL)
}

/** I-12 discovery chain: pythonPath setting -> python -> python3 -> Windows `py -3`.
 * A candidate must both run and import spec_workflow_mcp; the first runnable one is the fallback
 * so a missing package still reports PYTHON_PACKAGE_MISSING instead of PYTHON_MISSING. */
export function resolvePython(pythonPath = '') {
  const candidates = []
  if (pythonPath) {
    candidates.push({ command: pythonPath, prefix: [] })
  }
  candidates.push({ command: 'python', prefix: [] }, { command: 'python3', prefix: [] })
  if (process.platform === 'win32') {
    candidates.push({ command: 'py', prefix: ['-3'] })
  }
  let fallback = null
  for (const candidate of candidates) {
    const probe = spawnSync(candidate.command, [...candidate.prefix, '--version'], {
      timeout: 3000,
      windowsHide: true,
      shell: false
    })
    if (probe.error || probe.status !== 0) {
      continue
    }
    if (!fallback) {
      fallback = candidate
    }
    const imported = spawnSync(
      candidate.command,
      [...candidate.prefix, '-c', 'import spec_workflow_mcp'],
      { timeout: 5000, windowsHide: true, shell: false }
    )
    if (!imported.error && imported.status === 0) {
      return candidate
    }
  }
  return fallback
}

function commonArgs({ specRoot, batchesDir, batch }) {
  const args = []
  if (specRoot) {
    args.push('--root', specRoot)
  }
  if (batchesDir) {
    args.push('--batches-dir', batchesDir)
  }
  if (batch) {
    args.push('--batch', batch)
  }
  return args
}

export function createServiceClient({
  pythonPath = 'python',
  specRoot = '',
  batchesDir = '',
  gateTimeoutMs = 120000,
  env = {}
} = {}) {
  const python = resolvePython(pythonPath)
  function run(args, { input = null, timeoutMs = 15000 } = {}) {
    return new Promise((resolve, reject) => {
      if (!python) {
        reject(new ServiceError('PYTHON_MISSING', 'no usable Python interpreter found'))
        return
      }
      const child = spawn(python.command, [...python.prefix, '-m', 'spec_workflow_mcp', ...args], {
        cwd: specRoot || undefined,
        env: {
          ...process.env,
          PYTHONIOENCODING: 'utf-8',
          PYTHONUTF8: '1',
          ...env
        },
        windowsHide: true,
        shell: false
      })

      let stdout = ''
      let stderr = ''
      let settled = false
      const finish = (callback) => {
        if (settled) {
          return
        }
        settled = true
        clearTimeout(timer)
        callback()
      }
      const timer = setTimeout(
        () => {
          child.kill()
          finish(() => reject(new ServiceError('PYTHON_TIMEOUT', `exceeded ${timeoutMs}ms`)))
        },
        Math.max(1, timeoutMs)
      )

      child.on('error', (error) => {
        const code = error.code === 'ENOENT' ? 'PYTHON_MISSING' : 'PYTHON_EXIT_NONZERO'
        finish(() => reject(new ServiceError(code, String(error.message ?? error))))
      })
      child.stdout.on('data', (chunk) => {
        if (stdout.length < MAX_OUTPUT) {
          stdout += chunk.toString('utf8')
        }
      })
      child.stderr.on('data', (chunk) => {
        if (stderr.length < MAX_OUTPUT) {
          stderr += chunk.toString('utf8')
        }
      })
      child.on('close', (exitCode) => {
        finish(() => {
          if (exitCode !== 0) {
            let code = 'PYTHON_EXIT_NONZERO'
            let message = tail(stderr) || `exit ${exitCode}`
            if (stderr.includes('No module named spec_workflow_mcp')) {
              code = 'PYTHON_PACKAGE_MISSING'
              message = `spec_workflow_mcp is not installed for ${python?.command ?? pythonPath}`
            } else {
              try {
                const parsed = JSON.parse(stderr.trim())
                if (parsed && typeof parsed.code === 'string') {
                  code = parsed.code
                  message = parsed.message ?? message
                }
              } catch {
                // Keep the raw stderr tail.
              }
            }
            reject(new ServiceError(code, message, { exitCode, stderrTail: tail(stderr) }))
            return
          }
          try {
            resolve(stdout.trim() ? JSON.parse(stdout) : null)
          } catch {
            reject(
              new ServiceError('GATE_PARSE_ERROR', 'python service returned invalid JSON', {
                stdoutTail: tail(stdout)
              })
            )
          }
        })
      })

      if (input !== null) {
        child.stdin.end(input)
      } else {
        child.stdin.end()
      }
    })
  }

  return {
    status(batch) {
      return run(['status', '--json', ...commonArgs({ specRoot, batchesDir, batch })])
    },
    step(batch) {
      return run(['step', '--json', ...commonArgs({ specRoot, batchesDir, batch })])
    },
    gate(name, batch) {
      return run(
        ['gate', '--name', name, '--json', ...commonArgs({ specRoot, batchesDir, batch })],
        { timeoutMs: gateTimeoutMs + 5000 }
      )
    },
    audit(phase, batch) {
      return run(
        ['audit', '--phase', phase, '--json', ...commonArgs({ specRoot, batchesDir, batch })],
        { timeoutMs: gateTimeoutMs + 5000 }
      )
    },
    evidence(limit, batch) {
      return run([
        'evidence',
        '--limit',
        String(limit),
        '--json',
        ...commonArgs({ specRoot, batchesDir, batch })
      ])
    },
    append(record, batch) {
      return run(
        ['append-evidence', '--stdin', '--json', ...commonArgs({ specRoot, batchesDir, batch })],
        { input: JSON.stringify(record), timeoutMs: 5000 }
      )
    }
  }
}
