import { spawnSync } from 'node:child_process'

/**
 * P-001 PoC worker.
 * Verifies: (1) a forked worker can spawn Python; (2) a prompt gate can deny;
 * (3) tool events can be observed. Not a production implementation.
 */
export default async function activate(orca) {
  const py = spawnSync('python', ['-c', 'print("poc-python-ok")'], { encoding: 'utf8' })
  orca.log(
    'poc.python ' +
      JSON.stringify({
        status: py.status,
        stdout: (py.stdout ?? '').trim(),
        stderr: (py.stderr ?? '').trim(),
        error: py.error ? String(py.error.message ?? py.error) : null
      })
  )

  orca.commands.register('spec.status', async () =>
    JSON.stringify({ step: 'poc', gate: 'pending', source: 'worker' })
  )

  orca.hooks.on('agent.prompt.before', async () => {
    if (process.env.SPEC_GATE_FAIL === '1') {
      return { deny: 'Spec gate failed (P-001 PoC)' }
    }
    return undefined
  })

  orca.hooks.on('agent.tool.after', async (event) => {
    orca.log('poc.tool.after ' + JSON.stringify(event))
  })
}
