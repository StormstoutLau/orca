import {
  atom,
  Badge,
  Button,
  Heading,
  plugin,
  read,
  Row,
  set,
  Stack,
  Text,
  type PanelContext
} from 'orca'
import type { SpecStatus } from './protocol'

const statusAtom = atom<SpecStatus | null>(null)
const errorAtom = atom<string | null>(null)

async function refresh(): Promise<void> {
  try {
    set(statusAtom, await plugin.request('spec.status', {}))
    set(errorAtom, null)
  } catch (error) {
    set(errorAtom, String(error))
  }
}

export function setup(ctx: PanelContext): void {
  ctx.subscriptions.push(plugin.on('spec.updated', (status) => set(statusAtom, status)))
  void refresh()
}

export default function Panel() {
  const status = read(statusAtom)
  const error = read(errorAtom)
  return (
    <Stack gap="md">
      <Row justify="between">
        <Heading>Spec Console</Heading>
        <Button variant="ghost" icon="refresh" onPress={() => void refresh()}>
          Refresh
        </Button>
      </Row>
      {error ? <Text tone="danger">{error}</Text> : null}
      {!status ? (
        <Text muted size="xs">
          No status yet. Configure the Spec root in Settings → Plugins.
        </Text>
      ) : (
        <Stack gap="sm">
          <Row justify="between">
            <Text>Batch</Text>
            <Text>{status.batch}</Text>
          </Row>
          <Row justify="between">
            <Text>Step</Text>
            <Text>
              {status.step} {status.stepName}
            </Text>
          </Row>
          <Row justify="between">
            <Text>Gate</Text>
            <Badge
              tone={
                status.gate.status === 'failed'
                  ? 'danger'
                  : status.gate.status === 'passed'
                    ? 'success'
                    : 'neutral'
              }
            >
              {status.gate.status}
            </Badge>
          </Row>
          <Row justify="between">
            <Text>Evidence</Text>
            <Text>{status.evidenceCount}</Text>
          </Row>
          {status.warnings.slice(0, 50).map((warning) => (
            <Text key={warning} tone="warning">
              {warning}
            </Text>
          ))}
        </Stack>
      )}
    </Stack>
  )
}
