
import { useCallback, useEffect, useState } from 'react'
import {
  Activity,
  Brain,
  ChartCandlestick,
  LayoutDashboard,
  LogOut,
  RefreshCw,
  ShieldAlert,
  Star,
  Wallet,
  AlertTriangle,
  CheckCircle2,
  Info,
  Lightbulb,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import {
  getPortfolios,
  getPortfolioInsights,
} from '../services/portfolioService'
import type { Portfolio } from '../services/portfolioService'
import type {
  PortfolioInsightsResponse,
  PortfolioInsight,
} from '../types/portfolio'

const severityStyles = {
  HIGH: {
    badge: 'bg-red-500/10 text-red-400 border-red-500/20',
    icon: AlertTriangle,
    iconColor: 'text-red-400',
  },
  MEDIUM: {
    badge: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    icon: AlertTriangle,
    iconColor: 'text-amber-400',
  },
  LOW: {
    badge: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    icon: CheckCircle2,
    iconColor: 'text-emerald-400',
  },
  INFO: {
    badge: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    icon: Info,
    iconColor: 'text-blue-400',
  },
}

function AIInsights() {
  const navigate = useNavigate()
  const { logout } = useAuth()

  const [portfolios, setPortfolios] = useState<Portfolio[]>([])
  const [selectedId, setSelectedId] = useState<number | ''>('')
  const [result, setResult] = useState<PortfolioInsightsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadInsights = useCallback(async (portfolioId?: number) => {
    setLoading(true)
    setError('')

    try {
      const portfolioList = await getPortfolios()
      setPortfolios(portfolioList)

      const activeId = portfolioId ?? (selectedId || portfolioList[0]?.id)

      if (!activeId) {
        setSelectedId('')
        setResult(null)
        return
      }

      setSelectedId(Number(activeId))
      const response = await getPortfolioInsights(Number(activeId))
      setResult(response)
    } catch (err: unknown) {
      setResult(null)
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to load AI insights. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }, [selectedId])

  useEffect(() => {
    void loadInsights()
  }, [])

  const handlePortfolioChange = (value: string) => {
    const id = Number(value)
    setSelectedId(id)
    void loadInsights(id)
  }

  const severitySummary = result?.data.severity_summary
  const insights = result?.data.insights ?? []

  const cards = [
    {
      label: 'Total insights',
      value: result?.data.insight_count ?? 0,
      icon: Brain,
      color: 'text-emerald-400',
    },
    {
      label: 'High priority',
      value: severitySummary?.high ?? 0,
      icon: AlertTriangle,
      color: 'text-red-400',
    },
    {
      label: 'Medium priority',
      value: severitySummary?.medium ?? 0,
      icon: Activity,
      color: 'text-amber-400',
    },
    {
      label: 'Low priority',
      value: severitySummary?.low ?? 0,
      icon: CheckCircle2,
      color: 'text-blue-400',
    },
  ]

  return (
    <div className="min-h-screen bg-slate-950 text-white md:flex">
      <aside className="flex w-full flex-col border-b border-slate-800 bg-slate-900 md:min-h-screen md:w-64 md:border-b-0 md:border-r">
        <div className="border-b border-slate-800 px-6 py-5">
          <h1 className="text-xl font-bold">CryptoVision</h1>
          <p className="text-sm text-emerald-400">AI Platform</p>
        </div>

        <nav className="flex gap-2 overflow-x-auto p-3 md:flex-1 md:flex-col">
          {[
            { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
            { label: 'Markets', path: '/markets', icon: ChartCandlestick },
            { label: 'Watchlist', path: '/watchlist', icon: Star },
            { label: 'Portfolio', path: '/portfolio', icon: Wallet },
            { label: 'AI Insights', path: '/ai-insights', icon: Brain },
            { label: 'Risk Analysis', path: '/risk-analysis', icon: ShieldAlert },
          ].map((item) => {
            const Icon = item.icon
            const active = item.path === '/ai-insights'

            return (
              <button
                key={item.path}
                onClick={() => navigate(item.path)}
                className={`flex shrink-0 items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                  active
                    ? 'bg-emerald-500/10 font-semibold text-emerald-400'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`}
              >
                <Icon size={19} />
                {item.label}
              </button>
            )
          })}
        </nav>

        <button
          onClick={logout}
          className="hidden items-center gap-3 border-t border-slate-800 px-6 py-5 text-sm text-red-400 hover:bg-slate-800 md:flex"
        >
          <LogOut size={18} />
          Logout
        </button>
      </aside>

      <main className="min-w-0 flex-1">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 px-5 py-5 md:px-8">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-emerald-400">
              Intelligence Center
            </p>
            <h2 className="mt-1 text-2xl font-bold">AI Insights</h2>
          </div>

          <button
            onClick={() => void loadInsights(Number(selectedId) || undefined)}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2.5 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
          >
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            Refresh
          </button>
        </header>

        <div className="space-y-6 p-5 md:p-8">
          <section className="flex flex-wrap items-center justify-between gap-5 rounded-2xl border border-emerald-500/10 bg-gradient-to-r from-slate-900 to-slate-900/70 p-6 md:p-8">
            <div>
              <div className="mb-3 flex items-center gap-2 text-emerald-400">
                <Brain size={19} />
                <span className="text-sm">AI-powered portfolio intelligence</span>
              </div>
              <h3 className="text-2xl font-bold">Understand your investments</h3>
              <p className="mt-2 max-w-2xl text-sm text-slate-400">
                Review portfolio insights, identify potential concerns and
                understand the signals generated for your assets.
              </p>
            </div>

            <div className="min-w-56">
              <label className="mb-2 block text-xs text-slate-400">
                Select portfolio
              </label>
              <select
                value={selectedId}
                onChange={(event) => handlePortfolioChange(event.target.value)}
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none focus:border-emerald-500"
              >
                {portfolios.length === 0 && <option value="">No portfolios</option>}
                {portfolios.map((portfolio) => (
                  <option key={portfolio.id} value={portfolio.id}>
                    {portfolio.name}
                  </option>
                ))}
              </select>
            </div>
          </section>

          {error && (
            <div className="rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-400">
              {error}
            </div>
          )}

          {loading ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-12 text-center text-slate-400">
              <RefreshCw className="mx-auto mb-3 animate-spin text-emerald-400" />
              Loading AI insights...
            </div>
          ) : !portfolios.length ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-12 text-center">
              <Brain className="mx-auto mb-3 text-slate-500" size={36} />
              <h3 className="font-semibold">No portfolio available</h3>
              <p className="mt-2 text-sm text-slate-400">
                Create a portfolio and add assets to view AI insights.
              </p>
              <button
                onClick={() => navigate('/portfolio')}
                className="mt-5 rounded-lg bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
              >
                Go to Portfolio
              </button>
            </div>
          ) : (
            <>
              <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {cards.map((card) => {
                  const Icon = card.icon
                  return (
                    <div
                      key={card.label}
                      className="rounded-xl border border-slate-800 bg-slate-900 p-5"
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm text-slate-400">{card.label}</p>
                        <Icon size={20} className={card.color} />
                      </div>
                      <p className="mt-4 text-3xl font-bold">{card.value}</p>
                    </div>
                  )
                })}
              </section>

              <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5 md:p-6">
                <div className="flex items-center gap-2">
                  <Lightbulb className="text-emerald-400" size={20} />
                  <h3 className="text-lg font-semibold">Portfolio overview</h3>
                </div>
                <p className="mt-3 text-sm leading-6 text-slate-400">
                  {result?.data.summary || 'No portfolio summary is available yet.'}
                </p>
                {result?.data.key_insight && (
                  <div className="mt-5 rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
                    <p className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                      Key insight
                    </p>
                    <h4 className="mt-2 font-semibold">
                      {result.data.key_insight.title}
                    </h4>
                    <p className="mt-2 text-sm leading-6 text-slate-300">
                      {result.data.key_insight.message}
                    </p>
                  </div>
                )}
              </section>

              <section>
                <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-semibold">Detailed insights</h3>
                    <p className="mt-1 text-sm text-slate-500">
                      Recommendations and observations for this portfolio
                    </p>
                  </div>
                  {result?.data.generated_at && (
                    <p className="text-xs text-slate-500">
                      Generated: {new Date(result.data.generated_at).toLocaleString()}
                    </p>
                  )}
                </div>

                {insights.length === 0 ? (
                  <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center text-sm text-slate-400">
                    No detailed insights are available for this portfolio.
                  </div>
                ) : (
                  <div className="grid gap-4 lg:grid-cols-2">
                    {insights.map((insight: PortfolioInsight, index) => {
                      const style =
                        severityStyles[insight.severity] ?? severityStyles.INFO
                      const Icon = style.icon

                      return (
                        <article
                          key={`${insight.type}-${index}`}
                          className="rounded-xl border border-slate-800 bg-slate-900 p-5"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-3">
                            <div className="flex items-center gap-2">
                              <Icon size={18} className={style.iconColor} />
                              <span className="text-xs text-slate-500">
                                {insight.type}
                              </span>
                            </div>
                            <span
                              className={`rounded-full border px-3 py-1 text-xs font-semibold ${style.badge}`}
                            >
                              {insight.severity}
                            </span>
                          </div>
                          <h4 className="mt-4 font-semibold">{insight.title}</h4>
                          <p className="mt-2 text-sm leading-6 text-slate-400">
                            {insight.message}
                          </p>
                          <p className="mt-4 text-xs text-slate-500">
                            Priority: {insight.priority}
                          </p>
                        </article>
                      )
                    })}
                  </div>
                )}
              </section>
            </>
          )}
        </div>
      </main>
    </div>
  )
}

export default AIInsights
