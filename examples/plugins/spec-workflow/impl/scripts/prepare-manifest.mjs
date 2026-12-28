import { readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'

const pluginDir = join(import.meta.dirname, '..', 'plugin')
const templatePath = join(pluginDir, 'orca-plugin.template.json')
const outputPath = join(pluginDir, 'orca-plugin.json')

const args = process.argv.slice(2)
function option(name, fallback = '') {
  const index = args.indexOf(name)
  return index !== -1 ? (args[index + 1] ?? fallback) : fallback
}

const python = option('--python', 'python')
const specRoot = option('--spec-root')
const batchesDir = option('--batches-dir')
const activeBatch = option('--active-batch')
if (!python) {
  console.error(
    'usage: node examples/plugins/spec-workflow/impl/scripts/prepare-manifest.mjs [--python <path>] [--spec-root <dir>] [--batches-dir <dir>] [--active-batch <name>]'
  )
  process.exit(2)
}

const manifest = JSON.parse(await readFile(templatePath, 'utf8'))
const server = manifest.contributes.mcpServers[0]
server.command = python
const env = { ...server.env }
if (specRoot) {
  env.SPEC_ROOT = specRoot
}
if (batchesDir) {
  env.SPEC_BATCHES_DIR = batchesDir
}
if (Object.keys(env).length > 0) {
  server.env = env
}
const settings = Object.fromEntries(
  (manifest.contributes.settings ?? []).map((setting) => [setting.key, setting])
)
if (specRoot && settings.specRoot) {
  settings.specRoot.default = specRoot
}
if (batchesDir && settings.batchesDir) {
  settings.batchesDir.default = batchesDir
}
if (settings.pythonPath) {
  settings.pythonPath.default = python
}
if (activeBatch && settings.activeBatch) {
  settings.activeBatch.default = activeBatch
}

await writeFile(outputPath, `${JSON.stringify(manifest, null, 2)}\n`, 'utf8')
console.log(`wrote ${outputPath} with python=${python} env=${JSON.stringify(env)}`)
