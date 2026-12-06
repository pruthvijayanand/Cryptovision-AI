
import { useCallback, useEffect, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  Brain,
  ChartCandlestick,
  LayoutDashboard,
  LogOut,
  RefreshCw,
  ShieldAlert,
  Star,
  Wallet,
  TrendingDown,
  TrendingUp,
  Gauge,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import {
  getPortfolios,
  getPortfolioAnalytics,
} from '../services/portfolioService'
import type { Portfolio } from '../services/portfolioService'
import type { PortfolioAnalyticsResponse } from '../types/portfolio'

function RiskAnalysis() {
  const navigate = useNavigate()
  const { logout } = useAuth()

  const [portfolios, setPortfolios] = useState<Portfolio[]>([])
  const [selectedId, setSelectedId] = useState<number | ''>('')
  const [analytics, setAnalytics] =
    useState<PortfolioAnalyticsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadRiskAnalysis = useCallback(async (portfolioId?: number) => {
    setLoading(true)
    setError('')

    try {
      const portfolioList = await getPortfolios()
      setPortfolios(portfolioList)

      const activeId = portfolioId ?? (selectedId || portfolioList[0]?.id)

      if (!activeId) {
        setSelectedId('')
        setAnalytics(null)
        return
      }

      setSelectedId(Number(activeId))
      const response = await getPortfolioAnalytics(Number(activeId))
      setAnalytics(response)
    } catch (err: unknown) {
      setAnalytics(null)
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to load risk analysis. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }, [selectedId])

  useEffect(() => {
    void loadRiskAnalysis()
  }, [])

  const handlePortfolioChange = (value: string) => {
    const id = Number(value)
    setSelectedId(id)
    void loadRiskAnalysis(id)
  }

  const risk = analytics?.risk
  const contributors = risk?.risk_contributors.data?.contributors ?? []

  const volatility =
    risk?.historical_volatility.data?.historical_volatility

  const drawdown =
    risk?.maximum_drawdown.data?.maximum_drawdown_percentage

  const healthScore = risk?.health.data?.health_score
  const diversification = risk?.diversification_score
  const concentration = risk?.concentration_level ?? 'Unavailable'

  const getRiskColor = (value?: number) => {
    if (value === undefined || value === null) return 'text-slate-400'
    if (value >= 70) return 'text-red-400'
    if (value >= 40) return 'text-amber-400'
    return 'text-emerald-400'
  }

  const metrics = [
    {
      label: 'Diversification score',
      value:
        diversification !== undefined
          ? `${Number(diversification).toFixed(1)} / 100`
          : 'N/A',
      icon: Activity,
      color: 'text-emerald-400',
      description: 'Portfolio diversification indicator',
    },
    {
      label: 'Historical volatility',
      value:
        volatility !== undefined
          ? `${Number(volatility).toFixed(2)}%`
          : 'N/A',
      icon: TrendingUp,
      color: 'text-amber-400',
      description: risk?.historical_volatility.data?.volatility_level ?? 'Volatility level',
    },
    {
      label: 'Maximum drawdown',
      value:
        drawdown !== undefined
          ? `${Number(drawdown).toFixed(2)}%`
          : 'N/A',
      icon: TrendingDown,
      color: 'text-red-400',
      description: 'Historical maximum drawdown',
    },
    {
      label: 'Portfolio health',
      value:
        healthScore !== undefined
          ? `${Number(healthScore).toFixed(1)} / 100`
          : 'N/A',
      icon: Gauge,
      color: getRiskColor(healthScore),
      description: risk?.health.data?.health_level ?? 'Portfolio health score',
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
            const active = item.path === '/risk-analysis'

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
              Portfolio Protection
            </p>
            <h2 className="mt-1 text-2xl font-bold">Risk Analysis</h2>
          </div>

          <button
            onClick={() => void loadRiskAnalysis(Number(selectedId) || undefined)}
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
                <ShieldAlert size={19} />
                <span className="text-sm">Risk monitoring center</span>
              </div>
              <h3 className="text-2xl font-bold">Know your portfolio risk</h3>
              <p className="mt-2 max-w-2xl text-sm text-slate-400">
                Review diversification, volatility, drawdown and asset-level
                risk contribution using your portfolio analytics.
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
              Loading portfolio risk analysis...
            </div>
          ) : !portfolios.length ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900 p-12 text-center">
              <ShieldAlert className="mx-auto mb-3 text-slate-500" size={36} />
              <h3 className="font-semibold">No portfolio available</h3>
              <p className="mt-2 text-sm text-slate-400">
                Create a portfolio and add assets to view risk analytics.
              </p>
              <button
                onClick={() => navigate('/portfolio')}
                className="mt-5 rounded-lg bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
              >
                Go to Portfolio
              </button>
            </div>
          ) : !analytics ? (
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-8 text-center text-sm text-slate-400">
              Risk analytics are not available for this portfolio yet.
              Check that it contains assets and try refreshing.
            </div>
          ) : (
            <>
              <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {metrics.map((metric) => {
                  const Icon = metric.icon
                  return (
                    <div
                      key={metric.label}
                      className="rounded-xl border border-slate-800 bg-slate-900 p-5"
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm text-slate-400">{metric.label}</p>
                        <Icon size={20} className={metric.color} />
                      </div>
                      <p className="mt-4 text-2xl font-bold">{metric.value}</p>
                      <p className="mt-2 text-xs text-slate-500">
                        {metric.description}
                      </p>
                    </div>
                  )
                })}
              </section>

              <section className="grid gap-4 lg:grid-cols-2">
                <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
                  <div className="flex items-center gap-2">
                    <ShieldAlert className="text-emerald-400" size={20} />
                    <h3 className="font-semibold">Concentration risk</h3>
                  </div>
                  <p className="mt-5 text-2xl font-bold">{concentration}</p>
                  <p className="mt-2 text-sm text-slate-400">
                    Largest asset: {risk?.largest_asset?.symbol ?? 'N/A'}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Allocation: {
                      risk?.largest_allocation_percentage !== undefined
                        ? `${Number(risk.largest_allocation_percentage).toFixed(2)}%`
                        : 'N/A'
                    }
                  </p>
                  <p className="mt-4 text-xs text-slate-500">
                    Assets in portfolio: {risk?.asset_count ?? 0}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
                  <div className="flex items-center gap-2">
                    <Activity className="text-blue-400" size={20} />
                    <h3 className="font-semibold">Risk trend</h3>
                  </div>
                  <p className="mt-5 text-2xl font-bold">
                    {risk?.risk_trend.data?.risk_trend ?? 'Unavailable'}
                  </p>
                  <p className="mt-2 text-sm text-slate-400">
                    Risk trend based on the available portfolio analytics.
                  </p>
                  <div className="mt-4 rounded-lg bg-slate-800/70 p-3 text-xs text-slate-400">
                    Historical volatility status:{' '}
                    {risk?.historical_volatility.status ?? 'Unavailable'}
                  </div>
                </div>
              </section>

              <section className="rounded-2xl border border-slate-800 bg-slate-900 p-5 md:p-6">
                <div className="mb-5">
                  <h3 className="text-lg font-semibold">Asset risk contributors</h3>
                  <p className="mt-1 text-sm text-slate-500">
                    Contribution of individual holdings to portfolio risk
                  </p>
                </div>

                {!contributors.length ? (
                  <p className="rounded-lg bg-slate-800/50 p-5 text-center text-sm text-slate-400">
                    No asset-level risk contributor data is available.
                  </p>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[650px] text-left text-sm">
                      <thead>
                        <tr className="border-b border-slate-800 text-xs uppercase text-slate-500">
                          <th className="px-4 py-4">Asset</th>
                          <th className="px-4 py-4">Allocation</th>
                          <th className="px-4 py-4">Volatility</th>
                          <th className="px-4 py-4">Risk contribution</th>
                          <th className="px-4 py-4">Risk level</th>
                        </tr>
                      </thead>
                      <tbody>
                        {contributors.map((item) => (
                          <tr
                            key={item.coin_id}
                            className="border-b border-slate-800/70 last:border-0"
                          >
                            <td className="px-4 py-4">
                              <p className="font-semibold">{item.coin_name}</p>
                              <p className="mt-1 text-xs text-slate-500">
                                {item.symbol}
                              </p>
                            </td>
                            <td className="px-4 py-4">
                              {Number(item.allocation_percentage).toFixed(2)}%
                            </td>
                            <td className="px-4 py-4">
                              {Number(item.historical_volatility).toFixed(2)}%
                            </td>
                            <td className="px-4 py-4">
                              {Number(item.risk_contribution_percentage).toFixed(2)}%
                            </td>
                            <td className="px-4 py-4">
                              <span
                                className={`rounded-full px-3 py-1 text-xs font-semibold ${
                                  item.risk_level.toLowerCase() === 'high'
                                    ? 'bg-red-500/10 text-red-400'
                                    : item.risk_level.toLowerCase() === 'moderate'
                                      ? 'bg-amber-500/10 text-amber-400'
                                      : 'bg-emerald-500/10 text-emerald-400'
                                }`}
                              >
                                {item.risk_level}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>

              <section className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-5">
                <div className="flex items-start gap-3">
                  <AlertTriangle className="mt-0.5 shrink-0 text-amber-400" />
                  <div>
                    <h3 className="font-semibold text-amber-300">
                      Risk awareness
                    </h3>
                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      These metrics describe historical portfolio behaviour
                      and calculated risk indicators. They do not guarantee
                      future performance or predict future losses.
                    </p>
                  </div>
                </div>
              </section>
            </>
          )}
        </div>
      </main>
    </div>
  )
}

export default RiskAnalysis
