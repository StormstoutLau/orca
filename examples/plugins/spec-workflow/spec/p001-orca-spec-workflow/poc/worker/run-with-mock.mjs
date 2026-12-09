import activate from './main.mjs'

const logs = []
const commands = []
const hooks = []

const orca = {
  log: (message) => {
    logs.push(String(message))
    console.log('[worker] ' + String(message))
  },
  commands: {
    register: (id, handler) => {
      commands.push({ id, handler })
    }
  },
  hooks: {
    on: (name, handler) => {
      hooks.push({ name, handler })
    }
  },
  storage: { get: async () => null },
  settings: { get: async () => null },
  panels: { handle: () => undefined }
}

await activate(orca)

const promptHook = hooks.find((h) => h.name === 'agent.prompt.before')
const denied = promptHook ? await promptHook.handler({ prompt: 'poc' }) : null

console.log(
  JSON.stringify({
    commands: commands.map((c) => c.id),
    hooks: hooks.map((h) => h.name),
    denied: denied ?? null,
    logs
  })
)
