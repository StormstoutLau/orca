export type GateReading = {
  name: string | null
  status: 'pending' | 'passed' | 'failed'
  at: string | null
}

export type SpecStatus = {
  schemaVersion: number
  root: string
  batchesDir: string
  batch: string
  batchDir: string
  step: number
  stepName: string
  gate: GateReading
  strict: boolean
  evidenceCount: number
  warnings: string[]
  updatedAt: string
}

export type GateResult = {
  schemaVersion: number
  batch: string
  gate: string
  ok: boolean
  exitCode: number
  findings: string[]
  warnings: string[]
}

declare module 'orca' {
  // oxlint-disable-next-line typescript/consistent-type-definitions -- declaration merging needs an interface
  interface PluginRequests {
    'spec.status': { input: Record<string, never>; output: SpecStatus }
  }
  // oxlint-disable-next-line typescript/consistent-type-definitions -- declaration merging needs an interface
  interface PluginPanelEvents {
    'spec.updated': SpecStatus
  }
}
