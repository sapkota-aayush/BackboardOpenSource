import { useEffect, useState } from 'react'
import type { UsageMessage, RunRecord, Aggregated } from './types'

const HISTORY_KEY = 'backboard_usage_history'
const HISTORY_MAX = 10
// Vite: set VITE_WS_URL in .env for different host (e.g. ws://other:8765)
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8765'

function loadHistory(): RunRecord[] {
  try {
    const raw = localStorage.getItem(HISTORY_KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

function saveHistory(runs: RunRecord[]) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(runs.slice(0, HISTORY_MAX)))
  } catch {
    /* noop */
  }
}

export function aggregateRuns(runs: RunRecord[]): Aggregated {
  let tokens = 0
  let cost = 0
  const byAgent: Record<string, { tokens: number; cost: number }> = {}
  const byModel: Record<string, { tokens: number; cost: number }> = {}
  runs.forEach((r) => {
    tokens += r.total_tokens || 0
    cost += r.total_cost || 0
    Object.entries(r.by_agent || {}).forEach(([k, d]) => {
      if (!byAgent[k]) byAgent[k] = { tokens: 0, cost: 0 }
      byAgent[k].tokens += d.tokens || 0
      byAgent[k].cost += d.cost || 0
    })
    Object.entries(r.by_model || {}).forEach(([k, d]) => {
      if (!byModel[k]) byModel[k] = { tokens: 0, cost: 0 }
      byModel[k].tokens += d.tokens || 0
      byModel[k].cost += d.cost || 0
    })
  })
  return { total_tokens: tokens, total_cost: cost, by_agent: byAgent, by_model: byModel }
}

export function useUsageWebSocket() {
  const [status, setStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error' | 'done'>('connecting')
  const [current, setCurrent] = useState<UsageMessage>({})
  const [history, setHistory] = useState<RunRecord[]>(loadHistory)
  const [aggregated, setAggregated] = useState<Aggregated>(() => aggregateRuns(loadHistory()))

  useEffect(() => {
    const ws = new WebSocket(WS_URL)
    ws.onopen = () => setStatus('connected')
    ws.onclose = () => setStatus('disconnected')
    ws.onerror = () => setStatus('error')
    ws.onmessage = (e) => {
      const data: UsageMessage = JSON.parse(e.data)
      if (data.event === 'done') {
        setStatus('done')
        const runs = loadHistory()
        runs.unshift({
          timestamp: Date.now(),
          total_tokens: data.total_tokens ?? 0,
          total_cost: data.total_cost ?? 0,
          by_agent: data.by_agent ?? {},
          by_model: data.by_model ?? {},
        })
        saveHistory(runs)
        setHistory([...runs])
        setAggregated(aggregateRuns(runs))
      }
      setCurrent(data)
    }
    return () => ws.close()
  }, [])

  useEffect(() => {
    setHistory(loadHistory())
    setAggregated(aggregateRuns(loadHistory()))
  }, [])

  return { status, current, history, aggregated }
}
