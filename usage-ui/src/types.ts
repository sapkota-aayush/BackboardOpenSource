export type UsageEntry = { tokens: number; cost: number }

export interface UsageMessage {
  event?: 'usage' | 'done'
  agent?: string
  usage?: unknown
  total_tokens?: number
  total_cost?: number
  by_model?: Record<string, UsageEntry>
  by_agent?: Record<string, UsageEntry>
}

export interface RunRecord {
  timestamp: number
  total_tokens: number
  total_cost: number
  by_agent: Record<string, UsageEntry>
  by_model: Record<string, UsageEntry>
}

export interface Aggregated {
  total_tokens: number
  total_cost: number
  by_agent: Record<string, UsageEntry>
  by_model: Record<string, UsageEntry>
}
