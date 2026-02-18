import { fmtCost, fmtNum } from '../utils'

interface StatsCardProps {
  title: string
  tokens: number
  cost: number
  children?: React.ReactNode
}

export function StatsCard({ title, tokens, cost, children }: StatsCardProps) {
  return (
    <div className="card">
      {title ? <h3 className="card-title">{title}</h3> : null}
      <div className="row">
        <span className="label">Tokens</span>
        <span className="value">{fmtNum(tokens)}</span>
      </div>
      <div className="row">
        <span className="label">Cost</span>
        <span className="value cost">{fmtCost(cost)}</span>
      </div>
      {children}
    </div>
  )
}
