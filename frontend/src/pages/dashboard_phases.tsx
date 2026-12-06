import {
  Activity,
  Bell,
  Brain,
  ChartCandlestick,
  CircleDollarSign,
  LayoutDashboard,
  LogOut,
  Menu,
  PieChart as PieChartIcon,
  ShieldAlert,
  Star,
  TrendingDown,
  TrendingUp,
  Wallet,
  X,
} from 'lucide-react'

import { useEffect, useMemo, useState } from 'react'

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { useAuth } from '../hooks/useAuth'

import {
  getPortfolioAnalytics,
  getPortfolioInsights,
  getPortfolioSummary,
} from '../services/portfolioService'

import type {
  PortfolioAnalyticsResponse,
  PortfolioInsightsResponse,
  PortfolioSummaryResponse,
} from '../types/portfolio'


// =========================================================
// Constants
// =========================================================

const allocationColors = [
  '#34d399',
  '#a78bfa',
  '#60a5fa',
  '#f59e0b',
  '#f87171',
  '#22d3ee',
]

const axisTick = { fill: '#64748b', fontSize: 10 }

const navItems = [
  { label: 'Dashboard', icon: LayoutDashboard },
  { label: 'Markets', icon: ChartCandlestick },
  { label: 'Watchlist', icon: Star },
  { label: 'Portfolio', icon: Wallet },
  { label: 'AI Insights', icon: Brain },
  { label: 'Risk Analysis', icon: ShieldAlert },
]


// =========================================================
// Local types
//
// The risk object returned by the API has more fields than the
// shared type declares, so they are described here.
// =========================================================

interface RiskContributor {
  symbol: string
  coin_name: string
  risk_contribution_percentage: number
  allocation_percentage: number
  historical_volatility: number
  risk_level: string
}

interface RiskExtras {
  concentration_level?: string

  health?: {
    data?: {
      health_score?: number
      health_level?: string
    }
  }

  historical_volatility?: {
    data?: {
      historical_volatility?: number
      volatility_level?: string
    }
  }

  maximum_drawdown?: {
    data?: {
      maximum_drawdown_percentage?: number
    }
  }

  risk_trend?: {
    data?: {
      risk_trend?: string
    }
  }

  risk_contributors?: {
    data?: {
      contributors?: RiskContributor[]
    }
  }
}

interface PortfolioNameShape {
  portfolio?: {
    name?: string
  }
}


// =========================================================
// Helpers (outside the component so they are not re-created)
// =========================================================

const formatCurrency = (value: number | null | undefined) =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(Number(value) || 0)

const formatNumber = (value: number | null | undefined) =>
  value === null || value === undefined
    ? '--'
    : Number(value).toFixed(2)

const formatPercent = (value: number | null | undefined) =>
  value === null || value === undefined
    ? '--'
    : `${Number(value).toFixed(2)}%`

const formatDate = (value: string) =>
  new Date(value).toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
  })

const getRiskColor = (level?: string) => {
  const normalized = (level ?? '').toLowerCase()

  if (normalized.includes('high') || normalized.includes('increasing')) {
    return 'text-red-400'
  }

  if (
    normalized.includes('moderate') ||
    normalized.includes('medium') ||
    normalized.includes('stable')
  ) {
    return 'text-amber-400'
  }

  if (
    normalized.includes('low') ||
    normalized.includes('strong') ||
    normalized.includes('decreasing')
  ) {
    return 'text-emerald-400'
  }

  return 'text-slate-300'
}

const getInsightStyles = (severity: string) => {
  switch (severity) {
    case 'HIGH':
      return {
        border: 'border-red-500/20',
        background: 'bg-red-500/5',
        icon: 'bg-red-500/10 text-red-400',
        badge: 'bg-red-500/10 text-red-400',
      }

    case 'MEDIUM':
      return {
        border: 'border-amber-500/20',
        background: 'bg-amber-500/5',
        icon: 'bg-amber-500/10 text-amber-400',
        badge: 'bg-amber-500/10 text-amber-400',
      }

    case 'LOW':
      return {
        border: 'border-blue-500/20',
        background: 'bg-blue-500/5',
        icon: 'bg-blue-500/10 text-blue-400',
        badge: 'bg-blue-500/10 text-blue-400',
      }

    default:
      return {
        border: 'border-slate-700',
        background: 'bg-slate-800/30',
        icon: 'bg-slate-700 text-slate-300',
        badge: 'bg-slate-700 text-slate-300',
      }
  }
}


function Dashboard() {
  const { logout } = useAuth()

  const [sidebarOpen, setSidebarOpen] = useState(false)

  const [portfolioData, setPortfolioData] =
    useState<PortfolioSummaryResponse | null>(null)

  const [analyticsData, setAnalyticsData] =
    useState<PortfolioAnalyticsResponse | null>(null)

  const [insightsData, setInsightsData] =
    useState<PortfolioInsightsResponse | null>(null)

  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')


  // =========================================================
  // Load dashboard data
  // =========================================================

  useEffect(() => {
    const loadDashboardData = async () => {
      setLoading(true)
      setError('')

      const portfolioId = 1

      const [summaryResult, analyticsResult, insightsResult] =
        await Promise.allSettled([
          getPortfolioSummary(portfolioId),
          getPortfolioAnalytics(portfolioId),
          getPortfolioInsights(portfolioId),
        ])

      if (summaryResult.status === 'fulfilled') {
        setPortfolioData(summaryResult.value)
      } else {
        console.warn(
          'Portfolio summary request failed. Using analytics data as fallback.',
          summaryResult.reason,
        )
      }

      if (analyticsResult.status === 'fulfilled') {
        setAnalyticsData(analyticsResult.value)
      } else {
        console.error(
          'Portfolio analytics failed:',
          analyticsResult.reason,
        )
      }

      if (insightsResult.status === 'fulfilled') {
        setInsightsData(insightsResult.value)
      } else {
        console.error('AI insights failed:', insightsResult.reason)
      }

      // A summary failure alone should NOT break the dashboard,
      // because analytics already contains the performance data.
      if (
        analyticsResult.status === 'rejected' &&
        insightsResult.status === 'rejected'
      ) {
        setError('Unable to load portfolio analytics and AI insights.')
      }

      setLoading(false)
    }

    loadDashboardData()
  }, [])


  // =========================================================
  // Summary (primary: /summary, fallback: /analytics)
  // =========================================================

  const summary = useMemo(() => {
    if (portfolioData?.summary) {
      return portfolioData.summary
    }

    if (analyticsData?.performance) {
      return {
        total_invested: analyticsData.performance.total_invested,
        current_value: analyticsData.performance.total_value,
        profit_loss: analyticsData.performance.profit_loss,
        profit_loss_percent:
          analyticsData.performance.profit_loss_percentage,
      }
    }

    return null
  }, [portfolioData, analyticsData])

  const totalInvested = summary?.total_invested ?? 0
  const currentValue = summary?.current_value ?? 0
  const profitLoss = summary?.profit_loss ?? 0
  const profitLossPercent = summary?.profit_loss_percent ?? 0
  const isProfitable = profitLoss >= 0

  const portfolioName =
    (portfolioData as unknown as PortfolioNameShape | null)?.portfolio
      ?.name ??
    (analyticsData as unknown as PortfolioNameShape | null)?.portfolio
      ?.name ??
    'My Crypto Portfolio'


  // =========================================================
  // Risk
  // =========================================================

  const risk = analyticsData?.risk

  const riskDetails = risk as unknown as RiskExtras | undefined

  const riskLevel = riskDetails?.concentration_level ?? '--'

  const diversificationScore = risk?.diversification_score

  const healthScore = riskDetails?.health?.data?.health_score
  const healthLevel = riskDetails?.health?.data?.health_level ?? '--'

  const volatility =
    riskDetails?.historical_volatility?.data?.historical_volatility

  const volatilityLevel =
    riskDetails?.historical_volatility?.data?.volatility_level ?? '--'

  const maximumDrawdown =
    riskDetails?.maximum_drawdown?.data?.maximum_drawdown_percentage

  const riskTrend = riskDetails?.risk_trend?.data?.risk_trend ?? '--'

  const riskContributors =
    riskDetails?.risk_contributors?.data?.contributors


  // =========================================================
  // AI insights
  // =========================================================

  const severitySummary = insightsData?.data?.severity_summary

  const highPriorityCount = severitySummary?.high ?? 0
  const mediumPriorityCount = severitySummary?.medium ?? 0
  const lowPriorityCount = severitySummary?.low ?? 0
  const infoCount = severitySummary?.info ?? 0

  const totalInsightCount = insightsData?.data?.insight_count ?? 0

  const keyInsight = insightsData?.data?.key_insight

  const keyInsightStyles = keyInsight
    ? getInsightStyles(keyInsight.severity)
    : null


  // =========================================================
  // Holdings (summary first, analytics as fallback)
  // =========================================================

  const holdings = useMemo(
    () => portfolioData?.holdings ?? analyticsData?.holdings ?? [],
    [portfolioData, analyticsData],
  )

  const largestHolding = useMemo(() => {
    if (holdings.length === 0) {
      return null
    }

    return [...holdings].sort(
      (a, b) => b.allocation_percent - a.allocation_percent,
    )[0]
  }, [holdings])


  // =========================================================
  // Chart data
  // =========================================================

  const performanceHistory = useMemo(
    () => analyticsData?.performance_history ?? [],
    [analyticsData],
  )

  const performanceChartData = useMemo(
    () =>
      performanceHistory.map((point) => ({
        date: formatDate(point.recorded_at),
        portfolioValue: Number(point.total_value),
        investedValue: Number(point.total_invested),
      })),
    [performanceHistory],
  )

  const profitLossChartData = useMemo(
    () =>
      performanceHistory.map((point) => ({
        date: formatDate(point.recorded_at),
        profitLoss: Number(point.profit_loss),
        profitLossPercentage: Number(point.profit_loss_percentage),
      })),
    [performanceHistory],
  )

  const drawdownChartData = useMemo(() => {
    let peakValue = 0

    return performanceHistory.map((point) => {
      const portfolioValue = Number(point.total_value)

      peakValue = Math.max(peakValue, portfolioValue)

      const drawdownPercentage =
        peakValue > 0
          ? ((portfolioValue - peakValue) / peakValue) * 100
          : 0

      return {
        date: formatDate(point.recorded_at),
        portfolioValue,
        peakValue,
        drawdownPercentage,
      }
    })
  }, [performanceHistory])

  const assetAllocationData = useMemo(
    () =>
      holdings.map((holding) => ({
        name: holding.symbol,
        coinName: holding.coin_name,
        value: Number(holding.allocation_percent),
      })),
    [holdings],
  )

  const riskContributionData = useMemo(
    () =>
      (riskContributors ?? []).map((item) => ({
        name: item.symbol,
        coinName: item.coin_name,
        riskContribution: Number(item.risk_contribution_percentage),
        allocation: Number(item.allocation_percentage),
        volatility: Number(item.historical_volatility),
        riskLevel: item.risk_level,
      })),
    [riskContributors],
  )


  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">

      {/* Mobile overlay */}

      {sidebarOpen && (
        <button
          type="button"
          aria-label="Close sidebar"
          className="fixed inset-0 z-40 bg-black/60 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}


      {/* Sidebar */}

      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 border-r border-slate-800 bg-slate-900 transition-transform lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-full flex-col">
          <div className="flex h-16 items-center justify-between border-b border-slate-800 px-5">
            <div>
              <p className="text-lg font-bold text-white">CryptoVision</p>
              <p className="text-xs text-emerald-400">AI Platform</p>
            </div>

            <button
              type="button"
              className="text-slate-400 lg:hidden"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <X size={20} />
            </button>
          </div>

          <nav className="flex-1 space-y-2 p-4">
            {navItems.map(({ label, icon: Icon }) => (
              <button
                key={label}
                type="button"
                className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-left text-sm ${
                  label === 'Dashboard'
                    ? 'bg-emerald-500/10 text-emerald-400'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                }`}
              >
                <Icon size={19} />
                <span>{label}</span>
              </button>
            ))}
          </nav>

          <div className="border-t border-slate-800 p-4">
            <button
              type="button"
              onClick={logout}
              className="flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm text-red-400 hover:bg-red-500/10"
            >
              <LogOut size={19} />
              Logout
            </button>
          </div>
        </div>
      </aside>


      <div className="lg:pl-64">

        {/* Header */}

        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-800 bg-slate-950/95 px-4 backdrop-blur sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              className="text-slate-400 lg:hidden"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Menu size={22} />
            </button>

            <div>
              <p className="text-sm text-slate-400">CryptoVision AI</p>
              <p className="text-xs text-slate-600">
                Intelligent portfolio analytics
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <button
              type="button"
              className="relative text-slate-400"
              aria-label="Notifications"
            >
              <Bell size={20} />
              <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-emerald-400" />
            </button>

            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-500 font-semibold text-slate-950">
              P
            </div>
          </div>
        </header>


        <main className="mx-auto max-w-7xl space-y-6 p-4 sm:p-6">

          {/* Title */}

          <section>
            <p className="text-sm text-emerald-400">Portfolio Dashboard</p>
            <h2 className="mt-1 text-2xl font-bold text-white">
              {portfolioName}
            </h2>
            <p className="mt-2 text-sm text-slate-500">
              Real-time portfolio performance, AI insights and risk
              analytics.
            </p>
          </section>

          {error && (
            <div className="rounded-xl border border-red-500/20 bg-red-500/5 p-4 text-sm text-red-400">
              {error}
            </div>
          )}


          {/* Summary cards */}

          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500">Total Invested</p>
                  <p className="mt-2 text-xl font-semibold text-white">
                    {loading ? 'Loading...' : formatCurrency(totalInvested)}
                  </p>
                </div>
                <Wallet size={20} className="text-blue-400" />
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500">Current Value</p>
                  <p className="mt-2 text-xl font-semibold text-white">
                    {loading ? 'Loading...' : formatCurrency(currentValue)}
                  </p>
                </div>
                <CircleDollarSign size={20} className="text-emerald-400" />
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500">Profit / Loss</p>
                  <p
                    className={`mt-2 text-xl font-semibold ${
                      isProfitable ? 'text-emerald-400' : 'text-red-400'
                    }`}
                  >
                    {loading ? 'Loading...' : formatCurrency(profitLoss)}
                  </p>
                  <p
                    className={`mt-1 text-xs ${
                      isProfitable ? 'text-emerald-400' : 'text-red-400'
                    }`}
                  >
                    {formatPercent(profitLossPercent)}
                  </p>
                </div>

                {isProfitable ? (
                  <TrendingUp size={20} className="text-emerald-400" />
                ) : (
                  <TrendingDown size={20} className="text-red-400" />
                )}
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-slate-500">Portfolio Health</p>
                  <p className="mt-2 text-xl font-semibold text-white">
                    {formatNumber(healthScore)}
                  </p>
                  <p className={`mt-1 text-xs ${getRiskColor(healthLevel)}`}>
                    {healthLevel}
                  </p>
                </div>
                <Activity size={20} className="text-purple-400" />
              </div>
            </div>
          </section>


          {/* Performance + P/L history */}

          <section className="grid gap-6 xl:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-white">
                    Portfolio Performance
                  </h3>
                  <p className="mt-1 text-xs text-slate-500">
                    Portfolio value compared with invested amount
                  </p>
                </div>
                <TrendingUp size={19} className="text-emerald-400" />
              </div>

              <div className="mt-5 h-72">
                {performanceChartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={performanceChartData}>
                      <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                      <XAxis dataKey="date" tick={axisTick} />
                      <YAxis tick={axisTick} />
                      <Tooltip />
                      <Line
                        type="monotone"
                        dataKey="portfolioValue"
                        name="Portfolio Value"
                        stroke="#34d399"
                        strokeWidth={2.5}
                        dot={false}
                      />
                      <Line
                        type="monotone"
                        dataKey="investedValue"
                        name="Invested"
                        stroke="#64748b"
                        strokeWidth={2}
                        strokeDasharray="5 5"
                        dot={false}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center rounded-lg border border-dashed border-slate-800 text-sm text-slate-500">
                    No performance history available yet.
                  </div>
                )}
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-white">
                    Profit / Loss History
                  </h3>
                  <p className="mt-1 text-xs text-slate-500">
                    Historical portfolio profit and loss
                  </p>
                </div>

                {isProfitable ? (
                  <TrendingUp size={19} className="text-emerald-400" />
                ) : (
                  <TrendingDown size={19} className="text-red-400" />
                )}
              </div>

              <div className="mt-5 h-72">
                {profitLossChartData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={profitLossChartData}>
                      <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                      <XAxis dataKey="date" tick={axisTick} />
                      <YAxis tick={axisTick} />
                      <Tooltip />
                      <Line
                        type="monotone"
                        dataKey="profitLoss"
                        name="Profit / Loss"
                        stroke={isProfitable ? '#34d399' : '#f87171'}
                        strokeWidth={2.5}
                        dot={false}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center rounded-lg border border-dashed border-slate-800 text-sm text-slate-500">
                    No profit/loss history available yet.
                  </div>
                )}
              </div>
            </div>
          </section>


          {/* Historical drawdown */}

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-white">
                  Historical Drawdown
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Portfolio decline from its previous peak
                </p>
              </div>
              <TrendingDown size={19} className="text-red-400" />
            </div>

            <div className="mt-5 h-72">
              {drawdownChartData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={drawdownChartData}>
                    <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                    <XAxis dataKey="date" tick={axisTick} />
                    <YAxis
                      tick={axisTick}
                      tickFormatter={(value) =>
                        `${Number(value).toFixed(1)}%`
                      }
                    />
                    <Tooltip />
                    <Line
                      type="monotone"
                      dataKey="drawdownPercentage"
                      name="Drawdown"
                      stroke="#f87171"
                      strokeWidth={2.5}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center rounded-lg border border-dashed border-slate-800 text-sm text-slate-500">
                  No drawdown history available yet.
                </div>
              )}
            </div>
          </section>


          {/* Asset allocation + Risk contribution */}

          <section className="grid gap-6 xl:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-white">
                    Asset Allocation
                  </h3>
                  <p className="mt-1 text-xs text-slate-500">
                    Current portfolio distribution
                  </p>
                </div>
                <PieChartIcon size={19} className="text-purple-400" />
              </div>

              {assetAllocationData.length > 0 ? (
                <div className="mt-5 grid items-center gap-5 md:grid-cols-2">
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={assetAllocationData}
                          dataKey="value"
                          nameKey="name"
                          cx="50%"
                          cy="50%"
                          innerRadius={55}
                          outerRadius={90}
                          paddingAngle={3}
                        >
                          {assetAllocationData.map((item, index) => (
                            <Cell
                              key={`${item.name}-${index}`}
                              fill={
                                allocationColors[
                                  index % allocationColors.length
                                ]
                              }
                            />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>

                  <div className="space-y-3">
                    {assetAllocationData.map((item, index) => (
                      <div
                        key={item.name}
                        className="flex items-center justify-between"
                      >
                        <div className="flex items-center gap-2">
                          <span
                            className="h-2.5 w-2.5 rounded-full"
                            style={{
                              backgroundColor:
                                allocationColors[
                                  index % allocationColors.length
                                ],
                            }}
                          />
                          <span className="text-sm text-slate-300">
                            {item.name}
                          </span>
                        </div>

                        <span className="text-sm font-medium text-white">
                          {formatPercent(item.value)}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="mt-5 flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-800 text-sm text-slate-500">
                  No asset allocation data available.
                </div>
              )}
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-white">
                    Risk Contribution
                  </h3>
                  <p className="mt-1 text-xs text-slate-500">
                    Allocation-weighted contribution to portfolio risk
                  </p>
                </div>
                <ShieldAlert size={19} className="text-red-400" />
              </div>

              <div className="mt-5 h-64">
                {riskContributionData.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={riskContributionData} layout="vertical">
                      <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                      <XAxis type="number" tick={axisTick} />
                      <YAxis
                        type="category"
                        dataKey="name"
                        width={45}
                        tick={{ fill: '#94a3b8', fontSize: 11 }}
                      />
                      <Tooltip />
                      <Bar
                        dataKey="riskContribution"
                        name="Risk Contribution"
                        fill="#f87171"
                        radius={[0, 5, 5, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex h-full items-center justify-center rounded-lg border border-dashed border-slate-800 text-sm text-slate-500">
                    No risk contribution data available.
                  </div>
                )}
              </div>

              {riskContributionData.length > 0 && (
                <div className="mt-4 space-y-2">
                  {riskContributionData.map((item) => (
                    <div
                      key={item.name}
                      className="flex items-center justify-between text-xs"
                    >
                      <span className="text-slate-400">{item.name}</span>
                      <span className={getRiskColor(item.riskLevel)}>
                        {formatPercent(item.riskContribution)}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>


          {/* Risk overview */}

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-white">Risk Overview</h3>
                <p className="mt-1 text-xs text-slate-500">
                  Portfolio risk and diversification metrics
                </p>
              </div>
              <ShieldAlert size={19} className="text-amber-400" />
            </div>

            <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
              <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">
                <p className="text-xs text-slate-500">Risk Level</p>
                <p className={`mt-2 font-semibold ${getRiskColor(riskLevel)}`}>
                  {riskLevel}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">
                <p className="text-xs text-slate-500">Diversification</p>
                <p className="mt-2 font-semibold text-white">
                  {formatNumber(diversificationScore)}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">
                <p className="text-xs text-slate-500">Volatility</p>
                <p className="mt-2 font-semibold text-white">
                  {formatNumber(volatility)}
                </p>
                <p className={`mt-1 text-xs ${getRiskColor(volatilityLevel)}`}>
                  {volatilityLevel}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">
                <p className="text-xs text-slate-500">Maximum Drawdown</p>
                <p className="mt-2 font-semibold text-red-400">
                  {formatPercent(maximumDrawdown)}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">
                <p className="text-xs text-slate-500">Risk Trend</p>
                <p className={`mt-2 font-semibold ${getRiskColor(riskTrend)}`}>
                  {riskTrend}
                </p>
              </div>
            </div>
          </section>


          {/* AI insights */}

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-white">
                  AI Portfolio Insights
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Current portfolio intelligence and prioritized insights
                </p>
              </div>
              <Brain size={19} className="text-purple-400" />
            </div>

            <div className="mt-5 grid gap-3 sm:grid-cols-4">
              <div className="rounded-lg bg-red-500/5 p-4">
                <p className="text-xs text-slate-500">High</p>
                <p className="mt-1 text-xl font-semibold text-red-400">
                  {highPriorityCount}
                </p>
              </div>

              <div className="rounded-lg bg-amber-500/5 p-4">
                <p className="text-xs text-slate-500">Medium</p>
                <p className="mt-1 text-xl font-semibold text-amber-400">
                  {mediumPriorityCount}
                </p>
              </div>

              <div className="rounded-lg bg-blue-500/5 p-4">
                <p className="text-xs text-slate-500">Low</p>
                <p className="mt-1 text-xl font-semibold text-blue-400">
                  {lowPriorityCount}
                </p>
              </div>

              <div className="rounded-lg bg-slate-800/50 p-4">
                <p className="text-xs text-slate-500">Info</p>
                <p className="mt-1 text-xl font-semibold text-slate-300">
                  {infoCount}
                </p>
              </div>
            </div>

            {keyInsight && keyInsightStyles && (
              <div
                className={`mt-5 rounded-xl border p-4 ${keyInsightStyles.border} ${keyInsightStyles.background}`}
              >
                <div className="flex items-start gap-3">
                  <div className={`rounded-lg p-2 ${keyInsightStyles.icon}`}>
                    <Brain size={17} />
                  </div>

                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h4 className="font-medium text-white">
                        {keyInsight.title}
                      </h4>

                      <span
                        className={`rounded-full px-2 py-1 text-[10px] font-semibold ${keyInsightStyles.badge}`}
                      >
                        {keyInsight.severity}
                      </span>
                    </div>

                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      {keyInsight.message}
                    </p>
                  </div>
                </div>
              </div>
            )}

            {insightsData?.data?.insights?.length ? (
              <div className="mt-5 grid gap-3 lg:grid-cols-2">
                {insightsData.data.insights.map((insight) => {
                  const styles = getInsightStyles(insight.severity)

                  return (
                    <div
                      key={`${insight.type}-${insight.priority}`}
                      className={`rounded-xl border p-4 ${styles.border} ${styles.background}`}
                    >
                      <div className="flex items-start gap-3">
                        <div className={`rounded-lg p-2 ${styles.icon}`}>
                          <Brain size={16} />
                        </div>

                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h4 className="text-sm font-medium text-white">
                              {insight.title}
                            </h4>

                            <span
                              className={`rounded-full px-2 py-1 text-[10px] font-semibold ${styles.badge}`}
                            >
                              {insight.severity}
                            </span>
                          </div>

                          <p className="mt-2 text-xs leading-5 text-slate-400">
                            {insight.message}
                          </p>
                        </div>
                      </div>
                    </div>
                  )
                })}
              </div>
            ) : (
              <div className="mt-5 rounded-lg border border-dashed border-slate-800 p-6 text-center text-sm text-slate-500">
                No AI insights available yet.
              </div>
            )}

            <p className="mt-4 text-xs text-slate-600">
              {totalInsightCount} total insight
              {totalInsightCount === 1 ? '' : 's'}
            </p>
          </section>


          {/* Holdings */}

          <section className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-white">
                  Portfolio Holdings
                </h3>
                <p className="mt-1 text-xs text-slate-500">
                  Current assets, value and allocation
                </p>
              </div>
              <Wallet size={19} className="text-blue-400" />
            </div>

            <div className="mt-5 overflow-x-auto">
              {holdings.length > 0 ? (
                <table className="w-full min-w-[760px] text-left">
                  <thead>
                    <tr className="border-b border-slate-800 text-xs text-slate-500">
                      <th className="px-3 py-3 font-medium">Asset</th>
                      <th className="px-3 py-3 font-medium">Quantity</th>
                      <th className="px-3 py-3 font-medium">Current Price</th>
                      <th className="px-3 py-3 font-medium">Value</th>
                      <th className="px-3 py-3 font-medium">P/L</th>
                      <th className="px-3 py-3 font-medium">Allocation</th>
                    </tr>
                  </thead>

                  <tbody>
                    {holdings.map((holding) => {
                      const profitable = holding.profit_loss >= 0

                      // Use the API value when present, otherwise
                      // calculate it from quantity and buy price.
                      const invested =
                        Number(holding.quantity) * Number(holding.buy_price)

                      const holdingPercent =
                        (holding as { profit_loss_percent?: number })
                          .profit_loss_percent ??
                        (invested > 0
                          ? (holding.profit_loss / invested) * 100
                          : 0)

                      return (
                        <tr
                          key={holding.id}
                          className="border-b border-slate-800/70 last:border-0"
                        >
                          <td className="px-3 py-4">
                            <p className="font-medium text-white">
                              {holding.coin_name}
                            </p>
                            <p className="mt-1 text-xs text-slate-500">
                              {holding.symbol}
                            </p>
                          </td>

                          <td className="px-3 py-4 text-sm text-slate-300">
                            {holding.quantity}
                          </td>

                          <td className="px-3 py-4 text-sm text-slate-300">
                            {formatCurrency(Number(holding.current_price))}
                          </td>

                          <td className="px-3 py-4 text-sm text-slate-300">
                            {formatCurrency(Number(holding.current_value))}
                          </td>

                          <td className="px-3 py-4">
                            <p
                              className={`text-sm ${
                                profitable
                                  ? 'text-emerald-400'
                                  : 'text-red-400'
                              }`}
                            >
                              {formatCurrency(holding.profit_loss)}
                            </p>
                            <p
                              className={`mt-1 text-xs ${
                                profitable
                                  ? 'text-emerald-400'
                                  : 'text-red-400'
                              }`}
                            >
                              {formatPercent(holdingPercent)}
                            </p>
                          </td>

                          <td className="px-3 py-4">
                            <div className="flex items-center gap-3">
                              <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-800">
                                <div
                                  className="h-full rounded-full bg-emerald-400"
                                  style={{
                                    width: `${Math.min(
                                      Math.max(holding.allocation_percent, 0),
                                      100,
                                    )}%`,
                                  }}
                                />
                              </div>
                              <span className="text-xs text-slate-400">
                                {formatPercent(holding.allocation_percent)}
                              </span>
                            </div>
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              ) : (
                <div className="rounded-lg border border-dashed border-slate-800 p-8 text-center text-sm text-slate-500">
                  {loading
                    ? 'Loading portfolio...'
                    : 'No portfolio holdings available.'}
                </div>
              )}
            </div>
          </section>


          {/* Snapshot + risk summary */}

          <section className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h3 className="font-semibold text-white">Portfolio Snapshot</h3>

              <div className="mt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Assets</span>
                  <span className="text-sm text-white">{holdings.length}</span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">
                    Largest Holding
                  </span>
                  <span className="text-sm text-white">
                    {largestHolding
                      ? `${largestHolding.symbol} (${formatPercent(
                          largestHolding.allocation_percent,
                        )})`
                      : '--'}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Health</span>
                  <span className={`text-sm ${getRiskColor(healthLevel)}`}>
                    {formatNumber(healthScore)} — {healthLevel}
                  </span>
                </div>
              </div>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h3 className="font-semibold text-white">Risk Summary</h3>

              <div className="mt-4 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Concentration</span>
                  <span className={`text-sm ${getRiskColor(riskLevel)}`}>
                    {riskLevel}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Volatility</span>
                  <span
                    className={`text-sm ${getRiskColor(volatilityLevel)}`}
                  >
                    {formatNumber(volatility)}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Drawdown</span>
                  <span className="text-sm text-red-400">
                    {formatPercent(maximumDrawdown)}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-sm text-slate-500">Trend</span>
                  <span className={`text-sm ${getRiskColor(riskTrend)}`}>
                    {riskTrend}
                  </span>
                </div>
              </div>
            </div>
          </section>
        </main>
      </div>
    </div>
  )
}

export default Dashboard