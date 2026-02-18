import { useUsageWebSocket } from './useUsageWebSocket'
import { StatsCard } from './components/StatsCard'
import { DataTable } from './components/DataTable'
import { HistoryList } from './components/HistoryList'

const statusText: Record<string, string> = {
  connecting: 'Connecting…',
  connected: 'Connected',
  disconnected: 'Disconnected',
  error: 'Connection error',
  done: 'Session done — compare with Backboard dashboard',
}

function App() {
  const { status, current, history, aggregated } = useUsageWebSocket()
  const tokens = current.total_tokens ?? 0
  const cost = current.total_cost ?? 0
  const byAgent = current.by_agent ?? {}
  const byModel = current.by_model ?? {}

  return (
    <div className="app">
      <header className="header">
        <img src="/backboard-logo-dark.svg" alt="Backboard" className="logo" />
        <div className="header-text">
          <span>Live tokens & cost — compare with dashboard</span>
        </div>
      </header>

      <section className="section">
        <h2>This run</h2>
        <StatsCard title="" tokens={tokens} cost={cost} />
        <DataTable title="By agent" data={byAgent} nameHeader="Agent" />
        <DataTable title="By model" data={byModel} nameHeader="Model" />
      </section>

      <section className="section">
        <h2>Total (all runs)</h2>
        <StatsCard
          title=""
          tokens={aggregated.total_tokens}
          cost={aggregated.total_cost}
        />
        <DataTable title="By agent (all runs)" data={aggregated.by_agent} nameHeader="Agent" />
        <DataTable title="By model (all runs)" data={aggregated.by_model} nameHeader="Model" />
      </section>

      <p className={`status ${status}`}>{statusText[status] ?? status}</p>

      <section className="section">
        <h2>Run history</h2>
        <HistoryList runs={history} />
      </section>
    </div>
  )
}

export default App
