import { fmtCost, fmtNum } from '../utils'
import type { UsageEntry } from '../types'

interface DataTableProps {
  title: string
  data: Record<string, UsageEntry>
  nameHeader?: string
}

export function DataTable({ title, data, nameHeader = 'Name' }: DataTableProps) {
  const entries = Object.entries(data).sort((a, b) => (b[1].tokens || 0) - (a[1].tokens || 0))
  return (
    <div className="card">
      <div className="table-label">{title}</div>
      <table className="data-table">
        <thead>
          <tr>
            <th>{nameHeader}</th>
            <th>Tokens</th>
            <th>Cost</th>
          </tr>
        </thead>
        <tbody>
          {entries.length === 0 ? (
            <tr>
              <td colSpan={3}>—</td>
            </tr>
          ) : (
            entries.map(([key, d]) => (
              <tr key={key}>
                <td>{key}</td>
                <td>{fmtNum(d.tokens)}</td>
                <td>{fmtCost(d.cost)}</td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}
