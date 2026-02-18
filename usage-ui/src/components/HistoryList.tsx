import { useState } from 'react'
import { fmtCost, fmtNum, fmtTime } from '../utils'
import type { RunRecord } from '../types'

interface HistoryListProps {
  runs: RunRecord[]
}

export function HistoryList({ runs }: HistoryListProps) {
  const [expanded, setExpanded] = useState<number | null>(null)

  if (runs.length === 0) {
    return <div className="history-empty">No past runs yet.</div>
  }

  return (
    <div className="history">
      {runs.map((run, i) => {
        const isExp = expanded === i
        const byAgent = run.by_agent ?? {}
        const byModel = run.by_model ?? {}
        const agentEntries = Object.entries(byAgent).sort((a, b) => b[1].tokens - a[1].tokens)
        const modelEntries = Object.entries(byModel).sort((a, b) => b[1].tokens - a[1].tokens)
        return (
          <div
            key={run.timestamp + i}
            className={`history-item ${isExp ? 'expanded' : ''}`}
            onClick={() => setExpanded(isExp ? null : i)}
          >
            <div className="summary">
              <span className="time">{fmtTime(run.timestamp)}</span>
              <span>{fmtNum(run.total_tokens)} tokens · {fmtCost(run.total_cost)}</span>
            </div>
            <div className="breakdown">
              <div className="breakdown-title">By agent</div>
              <table className="data-table">
                <tbody>
                  {agentEntries.map(([k, d]) => (
                    <tr key={k}>
                      <td>{k}</td>
                      <td>{fmtNum(d.tokens)}</td>
                      <td>{fmtCost(d.cost)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className="breakdown-title">By model</div>
              <table className="data-table">
                <tbody>
                  {modelEntries.map(([k, d]) => (
                    <tr key={k}>
                      <td>{k}</td>
                      <td>{fmtNum(d.tokens)}</td>
                      <td>{fmtCost(d.cost)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )
      })}
    </div>
  )
}
