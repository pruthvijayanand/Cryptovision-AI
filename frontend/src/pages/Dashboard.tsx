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
import { useLocation, useNavigate } from 'react-router-dom'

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
import { useLiveCryptoPrices } from '../hooks/useLiveCryptoPrices'
import { getUserProfile } from '../services/authService'
import type { UserProfile } from '../services/authService'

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

// Helpers

// =========================================================

const formatNumber = (value: number) =>

  value.toLocaleString('en-US', {

    minimumFractionDigits: 2,

    maximumFractionDigits: 2,

  })

const formatDate = (value: string) =>

  new Date(value).toLocaleDateString('en-IN', {

    day: '2-digit',

    month: 'short',

  })

const getRiskColor = (level: string) => {

  const normalized = level.toLowerCase()

  if (normalized.includes('high')) {

    return 'text-red-400'

  }

  if (

    normalized.includes('moderate') ||

    normalized.includes('medium')

  ) {

    return 'text-amber-400'

  }

  if (

    normalized.includes('low') ||

    normalized.includes('strong')

  ) {

    return 'text-emerald-400'

  }

  return 'text-white'

}

const getTrendColor = (trend?: string) => {

  if (trend === 'Increasing') return 'text-red-400'

  if (trend === 'Decreasing') return 'text-emerald-400'

  return 'text-amber-400'

}

const getInsightStyles = (severity: string) => {

  switch (severity) {

    case 'HIGH':

      return {

        border: 'border-red-500/20',

        background: 'bg-red-500/5',

        badge: 'bg-red-500/10 text-red-400',

      }

    case 'MEDIUM':

      return {

        border: 'border-amber-500/20',

        background: 'bg-amber-500/5',

        badge: 'bg-amber-500/10 text-amber-400',

      }

    case 'LOW':

      return {

        border: 'border-blue-500/20',

        background: 'bg-blue-500/5',

        badge: 'bg-blue-500/10 text-blue-400',

      }

    default:

      return {

        border: 'border-slate-700',

        background: 'bg-slate-800/30',

        badge: 'bg-slate-700 text-slate-300',

      }

  }

}

const allocationColors = [

  '#34d399',

  '#a78bfa',

  '#60a5fa',

  '#f59e0b',

  '#f87171',

  '#22d3ee',

]

interface LiveCoinMetadata {
  name: string
  symbol: string
}

const LIVE_COIN_IDS = [
  'bitcoin',
  'ethereum',
  'binancecoin',
  'solana',
  'cardano',
  'ripple',
  'dogecoin',
  'polkadot',
  'avalanche-2',
  'chainlink',
] as const

const COIN_METADATA: Record<string, LiveCoinMetadata> = {
  bitcoin: {
    name: 'Bitcoin',
    symbol: 'BTC',
  },
  ethereum: {
    name: 'Ethereum',
    symbol: 'ETH',
  },
  binancecoin: {
    name: 'BNB',
    symbol: 'BNB',
  },
  solana: {
    name: 'Solana',
    symbol: 'SOL',
  },
  cardano: {
    name: 'Cardano',
    symbol: 'ADA',
  },
  ripple: {
    name: 'XRP',
    symbol: 'XRP',
  },
  dogecoin: {
    name: 'Dogecoin',
    symbol: 'DOGE',
  },
  polkadot: {
    name: 'Polkadot',
    symbol: 'DOT',
  },
  'avalanche-2': {
    name: 'Avalanche',
    symbol: 'AVAX',
  },
  chainlink: {
    name: 'Chainlink',
    symbol: 'LINK',
  },
}

interface RiskContributor {

  symbol: string

  coin_name: string

  risk_contribution_percentage: number

  allocation_percentage: number

  historical_volatility: number

  risk_level: string

}

function Dashboard() {

  const { logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [sidebarOpen, setSidebarOpen] = useState(false)

  const [userProfile, setUserProfile] =
    useState<UserProfile | null>(null)

  const [lastUpdated, setLastUpdated] =

    useState<Date | null>(null)

  const [portfolioData, setPortfolioData] =

    useState<PortfolioSummaryResponse | null>(null)

  const [analyticsData, setAnalyticsData] =

    useState<PortfolioAnalyticsResponse | null>(null)

  const [insightsData, setInsightsData] =

    useState<PortfolioInsightsResponse | null>(null)

  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')

  const {
    prices: livePrices,
    loading: livePricesLoading,
    error: livePricesError,
    lastUpdated: livePricesUpdatedAt,
    refresh: refreshLivePrices,
  } = useLiveCryptoPrices([...LIVE_COIN_IDS])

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

      // A summary failure alone should NOT break the dashboard.

      if (

        analyticsResult.status === 'rejected' &&

        insightsResult.status === 'rejected'

      ) {

        setError('Unable to load portfolio analytics and AI insights.')

      }

      setLastUpdated(new Date())

      setLoading(false)

    }

    loadDashboardData()

  }, [])

  // =========================================================
  // Load the authenticated user's profile
  // =========================================================

  useEffect(() => {
    let isMounted = true

    const loadUserProfile = async () => {
      try {
        const profile = await getUserProfile()

        if (isMounted) {
          setUserProfile(profile)
        }
      } catch (profileError) {
        console.error('Unable to load user profile:', profileError)
      }
    }

    void loadUserProfile()

    return () => {
      isMounted = false
    }
  }, [])

  const displayName =
    [userProfile?.first_name, userProfile?.last_name]
      .filter((name) => name?.trim())
      .join(' ') ||
    userProfile?.username ||
    'there'

  const avatarInitial = (
    userProfile?.first_name?.trim() ||
    userProfile?.username ||
    'U'
  ).charAt(0).toUpperCase()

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

  // =========================================================

  // Risk

  // =========================================================

  const risk = analyticsData?.risk

  const riskDetails = risk as

    | (typeof risk & {

        concentration_level?: string

        largest_allocation_percentage?: number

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

      })

    | undefined

  const riskLevel = riskDetails?.concentration_level ?? '--'

  const diversificationScore = risk?.diversification_score

  const healthScore = riskDetails?.health?.data?.health_score

  const healthLevel = riskDetails?.health?.data?.health_level

  const volatility =

    riskDetails?.historical_volatility?.data?.historical_volatility

  const volatilityLevel =

    riskDetails?.historical_volatility?.data?.volatility_level

  const maximumDrawdown =

    riskDetails?.maximum_drawdown?.data?.maximum_drawdown_percentage

  const riskTrend = riskDetails?.risk_trend?.data?.risk_trend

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

  // =========================================================

  // Holdings (summary first, analytics as fallback)

  // =========================================================

  const holdings =

    portfolioData?.holdings ?? analyticsData?.holdings ?? []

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

  const performanceHistory =

    analyticsData?.performance_history ?? []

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

  const riskContributors =

    riskDetails?.risk_contributors?.data?.contributors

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

  // =========================================================

  // Shared chart props

  // =========================================================

  const axisTick = { fill: '#64748b', fontSize: 10 }

  const chartMargin = { top: 10, right: 10, left: 10, bottom: 5 }

  return (

    <div className="min-h-screen bg-slate-950 text-white">

      

      {/* Mobile overlay */}

      {sidebarOpen && (

        <button

          type="button"

          aria-label="Close sidebar"

          onClick={() => setSidebarOpen(false)}

          className="fixed inset-0 z-40 bg-black/60 lg:hidden"

        />

      )}

      {/* Sidebar */}

      <aside

        className={`

          fixed inset-y-0 left-0 z-50

          w-64 border-r border-slate-800

          bg-slate-900

          transition-transform duration-200

          lg:translate-x-0

          ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}

        `}

      >

        <div className="flex h-16 items-center justify-between border-b border-slate-800 px-5">

          <div>

            <p className="text-lg font-bold">CryptoVision</p>

            <p className="text-xs text-emerald-400">AI Platform</p>

          </div>

          <button

            type="button"

            onClick={() => setSidebarOpen(false)}

            className="text-slate-400 hover:text-white lg:hidden"

            aria-label="Close sidebar"

          >

            <X size={20} />

          </button>

        </div>

        <nav className="space-y-1 p-4">
          {[
            { label: 'Dashboard', icon: LayoutDashboard, path: '/dashboard' },
            { label: 'Markets', icon: ChartCandlestick, path: '/markets' },
            { label: 'Watchlist', icon: Star, path: '/watchlist' },
            { label: 'Portfolio', icon: Wallet, path: '/portfolio' },
            { label: 'AI Insights', icon: Brain, path: '/ai-insights' },
            { label: 'Risk Analysis', icon: ShieldAlert, path: '/risk-analysis' },
          ].map(({ label, icon: Icon, path }) => {
            const isActive = location.pathname === path

            return (
              <button
                key={label}
                type="button"
                onClick={() => {
                  navigate(path)
                  setSidebarOpen(false)
                }}
                aria-current={isActive ? 'page' : undefined}
                className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm transition ${
                  isActive
                    ? 'bg-emerald-500/10 font-medium text-emerald-400'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`}
              >
                <Icon size={18} />
                {label}
              </button>
            )
          })}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 border-t border-slate-800 p-4">

          <button

            type="button"

            onClick={logout}

            className="flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm text-red-400 transition hover:bg-red-500/10"

          >

            <LogOut size={18} />

            Logout

          </button>

        </div>

      </aside>

      {/* Main */}

      <div className="lg:pl-64">

        {/* Header */}

        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-800 bg-slate-950/95 px-4 backdrop-blur sm:px-6">

          <button

            type="button"

            onClick={() => setSidebarOpen(true)}

            className="text-slate-400 hover:text-white lg:hidden"

            aria-label="Open sidebar"

          >

            <Menu size={22} />

          </button>

          <div className="hidden lg:block">

            <p className="text-sm text-slate-400">CryptoVision AI</p>

          </div>

          <div className="ml-auto flex items-center gap-4">
         
            <button

              type="button"

              className="relative rounded-lg p-2 text-slate-400 transition hover:bg-slate-800 hover:text-white"

              aria-label="Notifications"

            >

              <Bell size={20} />

              <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-emerald-400" />

            </button>

            <div
              className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-500 font-semibold text-slate-950"
              title={userProfile?.email || 'User account'}
              aria-label={`Signed in as ${displayName}`}
            >
              {avatarInitial}
            </div>

          </div>

        </header>

        <main className="p-4 sm:p-6">

          <div className="mx-auto max-w-7xl">

            {/* Initial loading state */}

            {loading && (

              <div className="mb-6 flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-3 text-sm text-slate-400">

                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-emerald-400" />

                Loading portfolio analytics...

              </div>

            )}

            {/* API error */}

            {error && (

              <div className="mb-6 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-400">
{error}

              </div>

            )}

            {/* Welcome */}

            <section className="mb-8">

              <p className="text-sm font-medium text-emerald-400">

                AI-Powered Crypto Intelligence

              </p>

              <h1 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
                Welcome back, {displayName}!
              </h1>

              <p className="mt-2 max-w-2xl text-sm text-slate-400">

                Monitor your cryptocurrency portfolio, market

                conditions, risk, and AI-generated insights from one

                dashboard.

              </p>

              {lastUpdated && (

                <div className="mt-3 flex items-center gap-2 text-xs text-slate-500">

                  <span className="h-2 w-2 rounded-full bg-emerald-400" />

                  <span>

                    Last updated:{' '}

                    {lastUpdated.toLocaleTimeString('en-IN', {

                      hour: '2-digit',

                      minute: '2-digit',

                      second: '2-digit',

                    })}

                  </span>

                </div>

              )}

            </section>

            {/* =================================================

                Summary cards

            ================================================= */}

            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

              {/* Portfolio value */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="flex items-center justify-between">

                  <p className="text-sm text-slate-400">Portfolio Value</p>

                  <CircleDollarSign size={20} className="text-emerald-400" />

                </div>

                <p className="mt-4 text-2xl font-bold">

                  {loading

                    ? 'Loading...'

                    : summary

                      ? `$${formatNumber(currentValue)}`

                      : '--'}

                </p>

                <p className="mt-1 text-xs text-slate-500">

                  Live portfolio value

                </p>

              </div>

              {/* Profit / loss */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="flex items-center justify-between">

                  <p className="text-sm text-slate-400">Profit / Loss</p>

                  {isProfitable ? (

                    <TrendingUp size={20} className="text-emerald-400" />

                  ) : (

                    <TrendingDown size={20} className="text-red-400" />

                  )}

                </div>

                <p

                  className={`mt-4 text-2xl font-bold ${

                    isProfitable ? 'text-emerald-400' : 'text-red-400'

                  }`}

                >

                  {loading

                    ? 'Loading...'

                    : summary

                      ? `${isProfitable ? '+' : ''}${profitLossPercent.toFixed(2)}%`

                      : '--'}

                </p>

                <p className="mt-1 text-xs text-slate-500">

                  Current portfolio performance

                </p>

              </div>

              {/* Portfolio risk */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="flex items-center justify-between">

                  <p className="text-sm text-slate-400">Portfolio Risk</p>

                  <ShieldAlert size={20} className="text-amber-400" />

                </div>

                <p className={`mt-4 text-2xl font-bold ${getRiskColor(riskLevel)}`}>

                  {loading ? 'Loading...' : riskLevel}

                </p>

                <p className="mt-1 text-xs text-slate-500">

                  {diversificationScore !== undefined

                    ? `Diversification score: ${diversificationScore.toFixed(2)}`

                    : 'Risk assessment'}

                </p>

              </div>

              {/* AI insights */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">

                <div className="flex items-center justify-between">

                  <p className="text-sm text-slate-400">AI Insights</p>

                  <Brain size={20} className="text-purple-400" />

                </div>

                <p className="mt-4 text-2xl font-bold">

                  {loading ? 'Loading...' : `${highPriorityCount} High`}

                </p>

                <p className="mt-1 text-xs text-slate-500">

                  {totalInsightCount} total portfolio insights

                </p>

              </div>

            </section>

            {/* =================================================

                Portfolio overview + Risk overview

            ================================================= */}

            <section className="mt-6 grid gap-6 xl:grid-cols-3">

              {/* Portfolio overview */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6 xl:col-span-2">

                <div className="flex items-center justify-between">

                  <div>

                    <h2 className="text-lg font-semibold">

                      Portfolio Overview

                    </h2>

                    <p className="mt-1 text-sm text-slate-500">

                      Current portfolio performance and risk metrics

                    </p>

                  </div>

                  <Activity size={20} className="text-emerald-400" />

                </div>

                {/* Metrics */}

                <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">

                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">

                    <p className="text-xs text-slate-500">Total Invested</p>

                    <p className="mt-2 text-lg font-semibold">

                      ${formatNumber(totalInvested)}

                    </p>

                  </div>

                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">

                    <p className="text-xs text-slate-500">Total Profit</p>

                    <p

                      className={`mt-2 text-lg font-semibold ${

                        isProfitable ? 'text-emerald-400' : 'text-red-400'

                      }`}

                    >

                      {isProfitable ? '+' : '-'}$

                      {formatNumber(Math.abs(profitLoss))}

                    </p>

                  </div>

                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">

                    <p className="text-xs text-slate-500">Portfolio Health</p>

                    <p className="mt-2 text-lg font-semibold">

                      {healthScore !== undefined

                        ? `${healthScore.toFixed(2)}/100`

                        : '--'}

                    </p>

                    <p className="mt-1 text-xs text-slate-500">

                      {healthLevel ?? 'Health score'}

                    </p>

                  </div>

                  <div className="rounded-lg border border-slate-800 bg-slate-950/50 p-4">

                    <p className="text-xs text-slate-500">Risk Trend</p>

                    <p

                      className={`mt-2 text-lg font-semibold ${getTrendColor(riskTrend)}`}

                    >

                      {riskTrend ?? '--'}

                    </p>

                  </div>

                </div>

                {/* Current performance */}

                <div className="mt-6 rounded-lg border border-slate-800 bg-slate-950/50 p-5">

                  <div className="flex items-center justify-between">

                    <div>

                      <p className="text-sm font-medium text-slate-300">

                        Current Portfolio Performance

                      </p>

                      <p className="mt-1 text-xs text-slate-500">

                        Based on current live asset values

                      </p>

                    </div>

                    <div

                      className={`flex items-center gap-2 text-sm font-semibold ${

                        isProfitable ? 'text-emerald-400' : 'text-red-400'

                      }`}

                    >

                      {isProfitable ? (

                        <TrendingUp size={18} />

                      ) : (

                        <TrendingDown size={18} />

                      )}

                      {isProfitable ? '+' : ''}

                      {profitLossPercent.toFixed(2)}%

                    </div>

                  </div>

                </div>

                {/* Portfolio performance history */}

                <div className="mt-6 border-t border-slate-800 pt-6">

                  <div className="flex items-center justify-between">

                    <div>

                      <h3 className="text-sm font-semibold text-slate-200">

                        Portfolio Performance History

                      </h3>

                      <p className="mt-1 text-xs text-slate-500">

                        Portfolio value compared with total invested amount

                      </p>

                    </div>

                    <Activity size={18} className="text-emerald-400" />

                  </div>

                  <div className="mt-5">

                    {performanceChartData.length > 0 ? (

                      <div className="h-64 w-full">

                        <ResponsiveContainer width="100%" height="100%">

                          <LineChart

                            data={performanceChartData}

                            margin={chartMargin}

                          >

                            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />

                            <XAxis

                              dataKey="date"

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                            />

                            <YAxis

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                              tickFormatter={(value) =>

                                `$${Number(value).toLocaleString()}`

                              }

                            />

                            <Tooltip

                              contentStyle={{

                                backgroundColor: '#0f172a',

                                border: '1px solid #334155',

                                borderRadius: '8px',

                                color: '#e2e8f0',

                                fontSize: '12px',

                              }}

                              labelStyle={{

                                color: '#94a3b8',

                                marginBottom: '4px',

                              }}

                            />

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

                              name="Invested Value"

                              stroke="#64748b"

                              strokeWidth={2}

                              strokeDasharray="5 5"

                              dot={false}

                            />

                          </LineChart>

                        </ResponsiveContainer>

                      </div>

                    ) : (

                      <div className="flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-700">

                        <div className="text-center">

                          <Activity size={24} className="mx-auto text-slate-600" />

                          <p className="mt-3 text-sm text-slate-500">

                            No performance history available yet.

                          </p>

                        </div>

                      </div>

                    )}

                  </div>

                </div>

                {/* Profit / loss history */}

                <div className="mt-6 border-t border-slate-800 pt-6">

                  <div className="flex items-center justify-between">

                    <div>

                      <h3 className="text-sm font-semibold text-slate-200">

                        Profit / Loss History

                      </h3>

                      <p className="mt-1 text-xs text-slate-500">

                        Historical portfolio profit and loss over time

                      </p>

                    </div>

                    {isProfitable ? (

                      <TrendingUp size={18} className="text-emerald-400" />

                    ) : (

                      <TrendingDown size={18} className="text-red-400" />

                    )}

                  </div>

                  <div className="mt-5">

                    {profitLossChartData.length > 0 ? (

                      <div className="h-64 w-full">

                        <ResponsiveContainer width="100%" height="100%">

                          <LineChart

                            data={profitLossChartData}

                            margin={chartMargin}

                          >

                            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />

                            <XAxis

                              dataKey="date"

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                            />

                            <YAxis

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                              tickFormatter={(value) =>

                                `$${Number(value).toLocaleString()}`

                              }

                            />

                            <Tooltip

                              contentStyle={{

                                backgroundColor: '#0f172a',

                                border: '1px solid #334155',

                                borderRadius: '8px',

                                color: '#e2e8f0',

                                fontSize: '12px',

                              }}

                              labelStyle={{

                                color: '#94a3b8',

                                marginBottom: '4px',

                              }}

                            />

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

                      </div>

                    ) : (

                      <div className="flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-700">

                        <div className="text-center">

                          <TrendingUp size={24} className="mx-auto text-slate-600" />

                          <p className="mt-3 text-sm text-slate-500">

                            No profit/loss history available yet.

                          </p>

                        </div>

                      </div>

                    )}

                  </div>

                </div>

                {/* Historical drawdown */}

                <div className="mt-6 border-t border-slate-800 pt-6">

                  <div className="flex items-center justify-between">

                    <div>

                      <h3 className="text-sm font-semibold text-slate-200">

                        Historical Drawdown

                      </h3>

                      <p className="mt-1 text-xs text-slate-500">

                        Portfolio decline from its previous peak

                      </p>

                    </div>

                    <TrendingDown size={18} className="text-red-400" />

                  </div>

                  <div className="mt-5">

                    {drawdownChartData.length > 0 ? (

                      <div className="h-64 w-full">

                        <ResponsiveContainer width="100%" height="100%">

                          <LineChart

                            data={drawdownChartData}

                            margin={chartMargin}

                          >

                            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />

                            <XAxis

                              dataKey="date"

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                            />

                            <YAxis

                              tick={axisTick}

                              axisLine={false}

                              tickLine={false}

                              tickFormatter={(value) =>

                                `${Number(value).toFixed(2)}%`

                              }

                            />

                            <Tooltip

                              contentStyle={{

                                backgroundColor: '#0f172a',

                                border: '1px solid #334155',

                                borderRadius: '8px',

                                color: '#e2e8f0',

                                fontSize: '12px',

                              }}

                              labelStyle={{

                                color: '#94a3b8',

                                marginBottom: '4px',

                              }}

                            />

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

                      </div>

                    ) : (

                      <div className="flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-700">

                        <div className="text-center">

                          <TrendingDown size={24} className="mx-auto text-slate-600" />

                          <p className="mt-3 text-sm text-slate-500">

                            No drawdown history available yet.

                          </p>

                        </div>

                      </div>

                    )}

                  </div>

                </div>

              </div>

              {/* Risk overview */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">

                <div className="flex items-center gap-3">

                  <div className="rounded-lg bg-amber-500/10 p-2 text-amber-400">

                    <ShieldAlert size={20} />

                  </div>

                  <div>

                    <h2 className="text-lg font-semibold">Risk Overview</h2>

                    <p className="text-sm text-slate-500">

                      Portfolio risk metrics

                    </p>

                  </div>

                </div>

                <div className="mt-6 space-y-4">

                  {/* Health */}

                  <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-4">

                    <div className="flex items-center justify-between">

                      <span className="text-sm text-slate-400">

                        Health Score

                      </span>

                      <span className="font-semibold">

                        {healthScore !== undefined

                          ? healthScore.toFixed(2)

                          : '--'}

                      </span>

                    </div>

                    <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-800">

                      <div

                        className="h-2 rounded-full bg-emerald-400 transition-all duration-500"

                        style={{

                          width: `${Math.min(

                            Math.max(healthScore ?? 0, 0),

                            100,

                          )}%`,

                        }}

                      />

                    </div>

                    <p className="mt-2 text-xs text-slate-500">

                      {healthLevel ?? 'Not available'}

                    </p>

                  </div>

                  {/* Volatility */}

                  <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-4">

                    <div className="flex items-center justify-between">

                      <span className="text-sm text-slate-400">

                        Historical Volatility

                      </span>

                      <span className="font-semibold">

                        {volatility !== undefined

                          ? volatility.toFixed(4)

                          : '--'}

                      </span>

                    </div>

                    <p className="mt-1 text-xs text-slate-500">

                      {volatilityLevel ?? 'Not available'}

                    </p>

                  </div>

                  {/* Drawdown */}

                  <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-4">

                    <div className="flex items-center justify-between">

                      <span className="text-sm text-slate-400">

                        Maximum Drawdown

                      </span>

                      <span className="font-semibold text-red-400">

                        {maximumDrawdown !== undefined

                          ? `${maximumDrawdown.toFixed(2)}%`

                          : '--'}

                      </span>

                    </div>

                  </div>

                  {/* Risk trend */}

                  <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-4">

                    <div className="flex items-center justify-between">

                      <span className="text-sm text-slate-400">

                        Risk Trend

                      </span>

                      <span className={`font-semibold ${getTrendColor(riskTrend)}`}>

                        {riskTrend ?? '--'}

                      </span>

                    </div>

                  </div>

                </div>

              </div>

            </section>

            {/* =================================================

                Asset allocation + Risk contribution

            ================================================= */}

            <section className="mt-6 grid gap-6 xl:grid-cols-2">

              {/* Asset allocation */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">

                <div className="flex items-center justify-between">

                  <div>

                    <h2 className="text-lg font-semibold">

                      Asset Allocation

                    </h2>

                    <p className="mt-1 text-sm text-slate-500">

                      Portfolio distribution by asset

                    </p>

                  </div>

                  <PieChartIcon size={20} className="text-purple-400" />

                </div>

                {assetAllocationData.length > 0 ? (

                  <div className="mt-6">

                    <div className="h-64">

                      <ResponsiveContainer width="100%" height="100%">

                        <PieChart>

                          <Pie

                            data={assetAllocationData}

                            dataKey="value"

                            nameKey="name"

                            cx="50%"

                            cy="50%"

                            innerRadius={65}

                            outerRadius={95}

                            paddingAngle={3}

                          >

                            {assetAllocationData.map((item, index) => (

                              <Cell

                                key={`${item.name}-${index}`}

                                fill={

                                  allocationColors[index % allocationColors.length]

                                }

                              />

                            ))}

                          </Pie>

                          <Tooltip />

                        </PieChart>

                      </ResponsiveContainer>

                    </div>

                    <div className="mt-4 space-y-3">

                      {assetAllocationData.map((item, index) => (

                        <div

                          key={item.name}

                          className="flex items-center justify-between"

                        >

                          <div className="flex items-center gap-2">

                            <span

                              className="h-3 w-3 rounded-full"

                              style={{

                                backgroundColor:

                                  allocationColors[index % allocationColors.length],

                              }}

                            />

                            <span className="text-sm text-slate-300">

                              {item.coinName}

                            </span>

                            <span className="text-xs uppercase text-slate-500">

                              {item.name}

                            </span>

                          </div>

                          <span className="text-sm font-semibold">

                            {item.value.toFixed(2)}%

                          </span>

                        </div>

                      ))}

                    </div>

                  </div>

                ) : (

                  <div className="mt-6 flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-700">

                    <p className="text-sm text-slate-500">

                      No allocation data available.

                    </p>

                  </div>

                )}

              </div>

              {/* Risk contribution */}

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">

                <div className="flex items-center justify-between">

                  <div>

                    <h2 className="text-lg font-semibold">

                      Risk Contribution

                    </h2>

                    <p className="mt-1 text-sm text-slate-500">

                      Contribution of each asset to portfolio risk

                    </p>

                  </div>

                  <ShieldAlert size={20} className="text-amber-400" />

                </div>

                {riskContributionData.length > 0 ? (

                  <div className="mt-6">

                    <div className="h-64">

                      <ResponsiveContainer width="100%" height="100%">

                        <BarChart

                          data={riskContributionData}

                          layout="vertical"

                          margin={{ top: 5, right: 15, left: 10, bottom: 5 }}

                        >

                          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />

                          <XAxis

                            type="number"

                            tick={axisTick}

                            axisLine={false}

                            tickLine={false}

                            tickFormatter={(value) =>

                              `${Number(value).toFixed(0)}%`

                            }

                          />

                          <YAxis

                            type="category"

                            dataKey="name"

                            tick={{ fill: '#cbd5e1', fontSize: 11 }}

                            axisLine={false}

                            tickLine={false}

                          />

                          <Tooltip />

                          <Bar

                            dataKey="riskContribution"

                            name="Risk Contribution"

                            fill="#f59e0b"

                            radius={[0, 4, 4, 0]}

                          />

                        </BarChart>

                      </ResponsiveContainer>

                    </div>

                    <div className="mt-4 space-y-3">

                      {riskContributionData.map((item) => (

                        <div

                          key={item.name}

                          className="rounded-lg border border-slate-800 bg-slate-950/40 p-3"

                        >

                          <div className="flex items-center justify-between">

                            <div>

                              <p className="text-sm font-medium">

                                {item.coinName}

                              </p>

                              <p className="text-xs uppercase text-slate-500">

                                {item.name} · {item.riskLevel}

                              </p>

                            </div>

                            <p className="text-sm font-semibold text-amber-400">

                              {item.riskContribution.toFixed(2)}%

                            </p>

                          </div>

                          <div className="mt-2 flex justify-between text-xs text-slate-500">

                            <span>

                              Allocation: {item.allocation.toFixed(2)}%

                            </span>

                            <span>

                              Volatility: {item.volatility.toFixed(4)}

                            </span>

                          </div>

                        </div>

                      ))}

                    </div>

                  </div>

                ) : (

                  <div className="mt-6 flex h-64 items-center justify-center rounded-lg border border-dashed border-slate-700">

                    <p className="text-center text-sm text-slate-500">

                      Risk contribution data requires sufficient market

                      history.

                    </p>

                  </div>

                )}

              </div>

            </section>

            {/* =================================================

                Market overview

            ================================================= */}

            <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900 p-6">

              <div className="flex items-center justify-between">

                <div>

                  <h2 className="text-lg font-semibold">Market Overview</h2>

                  <p className="mt-1 text-sm text-slate-500">

                    Live cryptocurrency market data

                  </p>

                </div>

                <ChartCandlestick size={20} className="text-emerald-400" />

              </div>

                            {/* Live market prices */}
              <div className="mt-6">
                <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h3 className="text-sm font-semibold text-slate-200">
                      Live Market Prices
                    </h3>
                    <p className="mt-1 text-xs text-slate-500">
                      Real-time prices powered by Binance
                    </p>
                  </div>

                  <button
                    type="button"
                    onClick={() => void refreshLivePrices()}
                    disabled={livePricesLoading}
                    className="w-fit rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {livePricesLoading ? 'Refreshing...' : 'Refresh'}
                  </button>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                  {LIVE_COIN_IDS.map((coinId) => {
                    const price = livePrices[coinId]

                    const metadata = COIN_METADATA[coinId]

                    const coinName = metadata?.name ?? coinId
                    const symbol = metadata?.symbol ?? coinId.toUpperCase()

                    return (
                      <div
                        key={coinId}
                        className="rounded-lg border border-slate-800 bg-slate-950/50 p-4"
                      >
                        <div className="flex items-start justify-between gap-4">
                          <div>
                            <p className="font-medium text-slate-200">
                              {coinName}
                            </p>
                            <p className="text-xs uppercase text-slate-500">
                              {symbol}
                            </p>
                          </div>

                          {price && (
                            <span
                              className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
                                price.price_change_24h >= 0
                                  ? 'bg-emerald-500/10 text-emerald-400'
                                  : 'bg-red-500/10 text-red-400'
                              }`}
                            >
                              {price.price_change_24h >= 0 ? '+' : ''}
                              {price.price_change_24h.toFixed(2)}%
                            </span>
                          )}
                        </div>

                        <p className="mt-4 text-2xl font-bold text-white">
                          {price
                            ? `$${price.current_price.toLocaleString('en-US', {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2,
                              })}`
                            : livePricesLoading
                              ? 'Loading...'
                              : 'Unavailable'}
                        </p>

                        <p className="mt-2 text-xs text-slate-500">
                          {price
                            ? `Source: ${price.source}`
                            : 'Live price unavailable'}
                        </p>
                      </div>
                    )
                  })}
                </div>

                <div className="mt-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-xs text-slate-500">
                    {livePricesUpdatedAt
                      ? `Updated ${livePricesUpdatedAt.toLocaleTimeString(
                          'en-IN',
                          {
                            hour: '2-digit',
                            minute: '2-digit',
                            second: '2-digit',
                          },
                        )}`
                      : 'Waiting for live prices...'}
                  </p>

                  {livePricesError && (
                    <p className="text-xs text-red-400">
                      {livePricesError}
                    </p>
                  )}
                </div>
              </div>

              {/* =====================================================
                  Your Portfolio Positions
              ===================================================== */}

              <div className="mt-8">
                <div className="mb-4">
                  <h3 className="text-sm font-semibold text-slate-200">
                    Your Portfolio Positions
                  </h3>
                  <p className="mt-1 text-xs text-slate-500">
                    Your current holdings and portfolio profit/loss
                  </p>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {holdings.length > 0 ? (
                  holdings.map((holding) => (
                    <div
                      key={holding.id}
                      className="rounded-lg border border-slate-800 bg-slate-950/50 p-4"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-medium">{holding.coin_name}</p>
                          <p className="text-xs uppercase text-slate-500">
                            {holding.symbol}
                          </p>
                        </div>

                        <p className="text-sm text-slate-300">
                          ${formatNumber(Number(holding.current_price))}
                        </p>
                      </div>

                      <div
                        className={`mt-4 flex items-center gap-2 text-sm font-medium ${
                          holding.profit_loss >= 0
                            ? 'text-emerald-400'
                            : 'text-red-400'
                        }`}
                      >
                        {holding.profit_loss >= 0 ? (
                          <TrendingUp size={16} />
                        ) : (
                          <TrendingDown size={16} />
                        )}

                        {holding.profit_loss >= 0 ? '+' : '-'}$
                        {formatNumber(Math.abs(holding.profit_loss))}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="sm:col-span-2 lg:col-span-3">
                    <div className="flex min-h-32 items-center justify-center rounded-lg border border-dashed border-slate-700">
                      <p className="text-sm text-slate-500">
                        No portfolio market snapshot available.
                      </p>
                    </div>
                  </div>
                )}
                </div>
              </div>
            </section>

            {/* =================================================

                AI insights

            ================================================= */}

            <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900 p-6">

              <div className="flex items-center gap-3">

                <div className="rounded-lg bg-purple-500/10 p-2 text-purple-400">

                  <Brain size={20} />

                </div>

                <div>

                  <h2 className="text-lg font-semibold">AI Insights</h2>

                  <p className="text-sm text-slate-500">

                    AI-generated portfolio analysis

                  </p>

                </div>

              </div>

              {/* Severity summary */}

              <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">

                <div className="rounded-lg border border-red-500/20 bg-red-500/5 p-4">

                  <p className="text-xs text-slate-400">High</p>

                  <p className="mt-2 text-xl font-semibold text-red-400">

                    {highPriorityCount}

                  </p>

                </div>

                <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-4">

                  <p className="text-xs text-slate-400">Medium</p>

                  <p className="mt-2 text-xl font-semibold text-amber-400">

                    {mediumPriorityCount}

                  </p>

                </div>

                <div className="rounded-lg border border-blue-500/20 bg-blue-500/5 p-4">

                  <p className="text-xs text-slate-400">Low</p>

                  <p className="mt-2 text-xl font-semibold text-blue-400">

                    {lowPriorityCount}

                  </p>

                </div>

                <div className="rounded-lg border border-slate-700 bg-slate-800/30 p-4">

                  <p className="text-xs text-slate-400">Info</p>

                  <p className="mt-2 text-xl font-semibold text-slate-300">

                    {infoCount}

                  </p>

                </div>

              </div>

              {/* Key insight */}

              {keyInsight && (

                <div className="mt-6 rounded-lg border border-purple-500/20 bg-purple-500/5 p-4">

                  <p className="text-xs font-medium text-purple-400">

                    Key Insight

                  </p>

                  <p className="mt-2 text-sm leading-6 text-slate-300">

                    {typeof keyInsight === 'string'

                      ? keyInsight

                      : JSON.stringify(keyInsight)}

                  </p>

                </div>

              )}

              {/* All insights */}

              {insightsData?.data?.insights &&

                insightsData.data.insights.length > 0 && (

                  <div className="mt-6">

                    <div className="mb-4 flex items-center justify-between">

                      <h3 className="text-sm font-semibold text-slate-300">

                        Detected Insights

                      </h3>

                      <span className="text-xs text-slate-500">

                        Priority ordered

                      </span>

                    </div>

                    <div className="space-y-3">

                      {insightsData.data.insights.map((insight) => {

                        const styles = getInsightStyles(insight.severity)

                        return (

                          <div

                            key={`${insight.type}-${insight.priority}`}

                            className={`rounded-lg border p-4 ${styles.border} ${styles.background}`}

                          >

                            <div className="flex items-start justify-between gap-4">

                              <div className="min-w-0">

                                <div className="flex flex-wrap items-center gap-2">

                                  <p className="font-medium text-white">

                                    {insight.title}

                                  </p>

                                  <span

                                    className={`rounded-full px-2 py-1 text-[10px] font-semibold uppercase ${styles.badge}`}

                                  >

                                    {insight.severity}

                                  </span>

                                </div>

                                <p className="mt-2 text-sm leading-6 text-slate-400">

                                  {insight.message}

                                </p>

                              </div>

                              <span className="shrink-0 text-xs text-slate-500">

                                P{insight.priority}

                              </span>

                            </div>

                          </div>

                        )

                      })}

                    </div>

                  </div>

                )}

            </section>

            {/* =================================================

                Portfolio holdings

            ================================================= */}

            <section className="mt-6 rounded-xl border border-slate-800 bg-slate-900 p-6">

              <div className="flex items-center justify-between">

                <div className="flex items-center gap-3">

                  <div className="rounded-lg bg-emerald-500/10 p-2 text-emerald-400">

                    <Wallet size={20} />

                  </div>

                  <div>

                    <h2 className="text-lg font-semibold">

                      Portfolio Holdings

                    </h2>

                    <p className="text-sm text-slate-500">

                      Your cryptocurrency holdings

                    </p>

                  </div>

                </div>

                {largestHolding && (

                  <div className="hidden text-right sm:block">

                    <p className="text-xs text-slate-500">

                      Largest allocation

                    </p>

                    <p className="text-sm font-semibold">

                      {largestHolding.symbol}{' '}

                      {Number(largestHolding.allocation_percent ?? 0).toFixed(2)}%

                    </p>

                  </div>

                )}

              </div>

              {holdings.length > 0 ? (

                <div className="mt-6 overflow-x-auto">

                  <table className="w-full min-w-[850px] text-left">

                    <thead className="border-b border-slate-800 text-xs uppercase text-slate-500">

                      <tr>

                        <th className="px-4 py-3">Asset</th>

                        <th className="px-4 py-3">Quantity</th>

                        <th className="px-4 py-3">Buy Price</th>

                        <th className="px-4 py-3">Current Price</th>

                        <th className="px-4 py-3">Value</th>

                        <th className="px-4 py-3">Allocation</th>

                        <th className="px-4 py-3">P/L</th>

                      </tr>

                    </thead>

                    <tbody>

                      {holdings.map((holding) => (

                        <tr

                          key={holding.id}

                          className="border-b border-slate-800/70 transition hover:bg-slate-800/30"

                        >

                          <td className="px-4 py-4">

                            <p className="font-medium">{holding.coin_name}</p>

                            <p className="text-xs uppercase text-slate-500">

                              {holding.symbol}

                            </p>

                          </td>

                          <td className="px-4 py-4 text-sm text-slate-300">

                            {holding.quantity}

                          </td>

                          <td className="px-4 py-4 text-sm text-slate-300">

                            ${formatNumber(Number(holding.buy_price))}

                          </td>

                          <td className="px-4 py-4 text-sm text-slate-300">

                            ${formatNumber(Number(holding.current_price))}

                          </td>

                          <td className="px-4 py-4 text-sm font-medium">

                            ${formatNumber(Number(holding.current_value))}

                          </td>

                          <td className="px-4 py-4 text-sm text-slate-300">

                            {holding.allocation_percent.toFixed(2)}%

                          </td>

                          <td

                            className={`px-4 py-4 text-sm font-medium ${

                              holding.profit_loss >= 0

                                ? 'text-emerald-400'

                                : 'text-red-400'

                            }`}

                          >

                            {holding.profit_loss >= 0 ? '+' : '-'}$

                            {formatNumber(Math.abs(holding.profit_loss))}

                          </td>

                        </tr>

                      ))}

                    </tbody>

                  </table>

                </div>

              ) : (

                <div className="mt-6 flex min-h-32 items-center justify-center rounded-lg border border-dashed border-slate-700">

                  <p className="text-sm text-slate-500">

                    {loading

                      ? 'Loading portfolio...'

                      : 'No portfolio holdings available.'}

                  </p>

                </div>

              )}

            </section>

            {/* Footer */}

            <div className="mt-6 flex flex-col gap-2 border-t border-slate-800 py-6 text-xs text-slate-600 sm:flex-row sm:items-center sm:justify-between">

              <p>CryptoVision AI</p>

              <div className="flex items-center gap-2">

                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />

                <p>

                  Portfolio data powered by live market data and AI analytics

                </p>

              </div>

            </div>

          </div>

        </main>

      </div>

    </div>

  )

}

export default Dashboard
