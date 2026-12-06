
import {
  Activity,
  ArrowDownUp,
  Bell,
  Brain,
  ChartCandlestick,
  CircleDollarSign,
  LayoutDashboard,
  LogOut,
  Menu,
  RefreshCw,
  Search,
  ShieldAlert,
  Star,
  TrendingDown,
  TrendingUp,
  Wallet,
  X,
} from 'lucide-react'

import { useEffect, useMemo, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

interface CryptoCoin {
  id: string
  name: string
  symbol: string
  image?: string
  current_price: number
  market_cap: number
  market_cap_rank: number
  price_change_percentage_24h: number
  total_volume: number
}

type SortOption = 'rank' | 'price' | 'change' | 'market_cap'

interface MarketApiResponse {
  status?: string
  count?: number
  data?: unknown
  results?: unknown
}

const API_URL = (
  import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api'
).replace(/\/+$/, '')

function toNumber(value: unknown, fallback = 0): number {
  if (typeof value === 'number' && Number.isFinite(value)) {
    return value
  }

  if (typeof value === 'string' && value.trim() !== '') {
    const parsed = Number(value)
    if (Number.isFinite(parsed)) return parsed
  }

  return fallback
}

function normalizeCoin(value: unknown): CryptoCoin | null {
  if (!value || typeof value !== 'object') return null

  const item = value as Record<string, unknown>

  if (
    typeof item.id !== 'string' ||
    typeof item.name !== 'string'
  ) {
    return null
  }

  return {
    id: item.id,
    name: item.name,
    symbol:
      typeof item.symbol === 'string'
        ? item.symbol
        : '',
    image:
      typeof item.image === 'string'
        ? item.image
        : undefined,
    current_price: toNumber(item.current_price),
    market_cap: toNumber(item.market_cap),
    market_cap_rank: toNumber(item.market_cap_rank, 999999),
    price_change_percentage_24h: toNumber(
      item.price_change_percentage_24h ?? item.price_change_24h,
    ),
    total_volume: toNumber(item.total_volume),
  }
}

function extractCoins(result: unknown): CryptoCoin[] {
  let items: unknown

  if (Array.isArray(result)) {
    items = result
  } else if (result && typeof result === 'object') {
    const response = result as MarketApiResponse

    if (Array.isArray(response.data)) {
      items = response.data
    } else if (Array.isArray(response.results)) {
      items = response.results
    }
  }

  if (!Array.isArray(items)) {
    throw new Error(
      'Unexpected market API response. Expected a list of coins in data or results.',
    )
  }

  return items
    .map(normalizeCoin)
    .filter((coin): coin is CryptoCoin => coin !== null)
}

export default function Markets() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [coins, setCoins] = useState<CryptoCoin[]>([])
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState<SortOption>('rank')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const controller = new AbortController()

    async function loadMarkets() {
      setLoading(true)
      setError(null)

      try {
        const response = await fetch(`${API_URL}/`, {
          method: 'GET',
          headers: {
            Accept: 'application/json',
          },
          signal: controller.signal,
        })

        if (!response.ok) {
          throw new Error(
            `Market API returned HTTP ${response.status}.`,
          )
        }

        const result: unknown = await response.json()
        const items = extractCoins(result)

        if (items.length === 0) {
          throw new Error(
            'The API responded successfully, but no valid cryptocurrency records were found.',
          )
        }

        setCoins(items)
      } catch (err) {
        if (
          err instanceof Error &&
          err.name === 'AbortError'
        ) {
          return
        }

        setError(
          err instanceof Error
            ? err.message
            : 'Unable to load cryptocurrency markets.',
        )
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    void loadMarkets()

    return () => controller.abort()
  }, [refreshKey])

  const filteredCoins = useMemo(() => {
    const query = search.trim().toLowerCase()

    return [...coins]
      .filter(
        (coin) =>
          coin.name.toLowerCase().includes(query) ||
          coin.symbol.toLowerCase().includes(query) ||
          coin.id.toLowerCase().includes(query),
      )
      .sort((a, b) => {
        switch (sortBy) {
          case 'price':
            return b.current_price - a.current_price

          case 'change':
            return (
              b.price_change_percentage_24h -
              a.price_change_percentage_24h
            )

          case 'market_cap':
            return b.market_cap - a.market_cap

          default:
            return a.market_cap_rank - b.market_cap_rank
        }
      })
  }, [coins, search, sortBy])

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      maximumFractionDigits: value < 1 ? 6 : 2,
    }).format(value)

  const formatCompact = (value: number) =>
    new Intl.NumberFormat('en-US', {
      notation: 'compact',
      maximumFractionDigits: 2,
    }).format(value)

  const handleRefresh = () => {
    if (!loading) {
      setRefreshKey((value) => value + 1)
    }
  }

  const navigationItems = [
    { label: 'Dashboard', icon: LayoutDashboard, path: '/dashboard' },
    { label: 'Markets', icon: ChartCandlestick, path: '/markets' },
    { label: 'Watchlist', icon: Star, path: '/watchlist' },
    { label: 'Portfolio', icon: Wallet, path: '/portfolio' },
    { label: 'AI Insights', icon: Brain, path: '/ai-insights' },
    { label: 'Risk Analysis', icon: ShieldAlert, path: '/risk-analysis' },
  ]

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
          {navigationItems.map(({ label, icon: Icon, path }) => {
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

      {/* Main content */}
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

            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-500 font-semibold text-slate-950">
              P
            </div>
          </div>
        </header>

        {/* Page */}
        <main className="p-4 sm:p-6">
          <div className="mx-auto max-w-7xl space-y-6">

            {/* Page heading */}
            <section>
              <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="text-sm font-medium text-emerald-400">
                    Crypto Market Intelligence
                  </p>

                  <h1 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
                    Cryptocurrency Markets
                  </h1>

                  <p className="mt-2 max-w-2xl text-sm text-slate-400">
                    Explore cryptocurrency prices, market capitalization
                    and 24-hour market movements.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={handleRefresh}
                  disabled={loading}
                  className="flex w-fit items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm font-medium text-slate-300 transition hover:bg-slate-800 hover:text-white disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <RefreshCw
                    size={16}
                    className={loading ? 'animate-spin' : ''}
                  />
                  {loading ? 'Refreshing...' : 'Refresh Markets'}
                </button>
              </div>
            </section>

            {/* Loading state */}
            {loading && (
              <div className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-3 text-sm text-slate-400">
                <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-emerald-400" />
                Loading cryptocurrency market data...
              </div>
            )}

            {/* Error state */}
            {error && (
              <div
                role="alert"
                className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-4 text-sm text-red-400"
              >
                <p className="font-semibold">
                  Unable to load market data
                </p>

                <p className="mt-2">{error}</p>

                <p className="mt-1 text-red-400/80">
                  Confirm that Django is running and VITE_API_URL
                  points to your backend API.
                </p>

                <button
                  type="button"
                  onClick={handleRefresh}
                  disabled={loading}
                  className="mt-3 rounded-lg border border-red-500/30 px-3 py-2 text-xs font-medium transition hover:bg-red-500/10 disabled:opacity-50"
                >
                  Try again
                </button>
              </div>
            )}

            {/* Summary cards */}
            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-400">Coins Loaded</p>
                  <CircleDollarSign size={20} className="text-emerald-400" />
                </div>

                <p className="mt-4 text-2xl font-bold">
                  {loading && coins.length === 0 ? 'Loading...' : coins.length}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Available cryptocurrency records
                </p>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-400">Matching Results</p>
                  <Search size={20} className="text-purple-400" />
                </div>

                <p className="mt-4 text-2xl font-bold">
                  {filteredCoins.length}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Based on your search and filters
                </p>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-400">Market Data Source</p>
                  <Activity size={20} className="text-emerald-400" />
                </div>

                <p className="mt-4 text-xl font-bold">
                  Django Market API
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Connected backend data
                </p>
              </div>
            </section>

            {/* Market table */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-4 sm:p-6">

              <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h2 className="text-lg font-semibold">
                    Market Overview
                  </h2>

                  <p className="mt-1 text-sm text-slate-500">
                    Cryptocurrency prices and market performance
                  </p>
                </div>

                <ChartCandlestick
                  size={21}
                  className="hidden text-emerald-400 sm:block"
                />
              </div>

              {/* Search and sorting */}
              <div className="mt-6 flex flex-col gap-3 lg:flex-row">

                <div className="relative min-w-0 flex-1">
                  <Search
                    size={18}
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
                  />

                  <input
                    type="search"
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    placeholder="Search Bitcoin, BTC or bitcoin..."
                    aria-label="Search cryptocurrencies"
                    className="w-full rounded-lg border border-slate-800 bg-slate-950 py-3 pl-10 pr-4 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/10"
                  />
                </div>

                <div className="relative lg:w-64">
                  <ArrowDownUp
                    size={16}
                    className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
                  />

                  <select
                    value={sortBy}
                    onChange={(event) =>
                      setSortBy(event.target.value as SortOption)
                    }
                    aria-label="Sort cryptocurrencies"
                    className="w-full appearance-none rounded-lg border border-slate-800 bg-slate-950 py-3 pl-10 pr-4 text-sm text-slate-300 outline-none transition focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/10"
                  >
                    <option value="rank">Market rank</option>
                    <option value="price">Price: high to low</option>
                    <option value="change">24-hour change: high to low</option>
                    <option value="market_cap">Market cap: high to low</option>
                  </select>
                </div>

                <button
                  type="button"
                  onClick={handleRefresh}
                  disabled={loading}
                  className="flex items-center justify-center gap-2 rounded-lg bg-emerald-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50 lg:w-auto"
                >
                  <RefreshCw
                    size={16}
                    className={loading ? 'animate-spin' : ''}
                  />
                  Refresh
                </button>
              </div>

              {/* Market results */}
              <div className="mt-6">

                {loading && coins.length === 0 ? (
                  <div className="flex h-56 items-center justify-center rounded-lg border border-dashed border-slate-700">
                    <div className="text-center">
                      <RefreshCw
                        size={26}
                        className="mx-auto animate-spin text-emerald-400"
                      />
                      <p className="mt-3 text-sm text-slate-400">
                        Loading cryptocurrency markets...
                      </p>
                    </div>
                  </div>
                ) : !error && filteredCoins.length === 0 ? (
                  <div className="flex h-56 items-center justify-center rounded-lg border border-dashed border-slate-700">
                    <div className="text-center">
                      <Search
                        size={26}
                        className="mx-auto text-slate-600"
                      />
                      <p className="mt-3 text-sm text-slate-400">
                        No matching cryptocurrencies found.
                      </p>
                      <p className="mt-1 text-xs text-slate-600">
                        Try another coin name or symbol.
                      </p>
                    </div>
                  </div>
                ) : !error ? (
                  <div className="overflow-x-auto rounded-lg border border-slate-800">
                    <table className="w-full min-w-[850px] text-left text-sm">

                      <thead className="border-b border-slate-800 bg-slate-950/70 text-xs uppercase tracking-wider text-slate-500">
                        <tr>
                          <th className="px-5 py-4">Rank / Coin</th>
                          <th className="px-5 py-4 text-right">Price</th>
                          <th className="px-5 py-4 text-right">24h Change</th>
                          <th className="px-5 py-4 text-right">Market Cap</th>
                          <th className="px-5 py-4 text-right">24h Volume</th>
                        </tr>
                      </thead>

                      <tbody className="divide-y divide-slate-800/70">
                        {filteredCoins.map((coin) => {
                          const isPositive =
                            coin.price_change_percentage_24h >= 0

                          return (
                            <tr
                              key={coin.id}
                              className="transition hover:bg-slate-800/30"
                            >
                              {/* Coin */}
                              <td className="px-5 py-4">
                                <div className="flex items-center gap-3">
                                  {coin.image ? (
                                    <img
                                      src={coin.image}
                                      alt={`${coin.name} logo`}
                                      className="h-9 w-9 rounded-full bg-slate-800 object-cover"
                                      loading="lazy"
                                      onError={(event) => {
                                        event.currentTarget.style.visibility = 'hidden'
                                      }}
                                    />
                                  ) : (
                                    <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-800 text-xs font-semibold text-slate-400">
                                      {coin.symbol.slice(0, 3).toUpperCase()}
                                    </div>
                                  )}

                                  <div>
                                    <p className="font-semibold text-slate-200">
                                      {coin.name}
                                    </p>

                                    <p className="mt-0.5 text-xs uppercase text-slate-500">
                                      {coin.market_cap_rank < 999999
                                        ? `#${coin.market_cap_rank}`
                                        : 'Unranked'}
                                      {' · '}
                                      {coin.symbol}
                                    </p>
                                  </div>
                                </div>
                              </td>

                              {/* Price */}
                              <td className="px-5 py-4 text-right font-medium tabular-nums text-slate-200">
                                {formatCurrency(coin.current_price)}
                              </td>

                              {/* Change */}
                              <td className="px-5 py-4 text-right">
                                <span
                                  className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold ${
                                    isPositive
                                      ? 'bg-emerald-500/10 text-emerald-400'
                                      : 'bg-red-500/10 text-red-400'
                                  }`}
                                >
                                  {isPositive ? (
                                    <TrendingUp size={13} />
                                  ) : (
                                    <TrendingDown size={13} />
                                  )}

                                  {isPositive ? '+' : ''}
                                  {coin.price_change_percentage_24h.toFixed(2)}%
                                </span>
                              </td>

                              {/* Market cap */}
                              <td className="px-5 py-4 text-right tabular-nums text-slate-300">
                                ${formatCompact(coin.market_cap)}
                              </td>

                              {/* Volume */}
                              <td className="px-5 py-4 text-right tabular-nums text-slate-300">
                                ${formatCompact(coin.total_volume)}
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>

                    </table>
                  </div>
                ) : null}

                {/* Footer information */}
                {!loading && !error && (
                  <div className="mt-4 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                    <p className="text-xs text-slate-500">
                      Showing {filteredCoins.length} of {coins.length} cryptocurrencies
                    </p>

                    <p className="text-xs text-slate-500">
                      Market values may be delayed or cached.
                    </p>
                  </div>
                )}

              </div>
            </section>

            {/* Footer */}
            <footer className="flex flex-col gap-2 border-t border-slate-800 py-6 text-xs text-slate-600 sm:flex-row sm:items-center sm:justify-between">
              <p>CryptoVision AI</p>

              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                <p>Cryptocurrency market intelligence</p>
              </div>
            </footer>

          </div>
        </main>
      </div>
    </div>
  )
}
