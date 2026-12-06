
import {
  Activity,
  Bell,
  Brain,
  ChartCandlestick,
  LayoutDashboard,
  LogOut,
  Menu,
  RefreshCw,
  ShieldAlert,
  Star,
  Wallet,
  X,
  Plus,
  Trash2,
} from 'lucide-react'

import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import axios from 'axios'
import apiClient from '../services/api'
import { useAuth } from '../hooks/useAuth'

interface WatchlistCoin {
  id: number
  coin_id?: string
  coin_name?: string
  cryptocurrency?: string
  name?: string
  symbol?: string
  image?: string
  current_price?: number
  market_cap?: number
  price_change_percentage_24h?: number
}

interface ApiResponse<T> {
  status?: string
  count?: number
  data?: T[]
  results?: T[]
}

interface CoinDetails {
  coin_name: string
  symbol: string
}

const COIN_DETAILS: Record<string, CoinDetails> = {
  bitcoin: { coin_name: 'Bitcoin', symbol: 'BTC' },
  ethereum: { coin_name: 'Ethereum', symbol: 'ETH' },
  tether: { coin_name: 'Tether', symbol: 'USDT' },
  binancecoin: { coin_name: 'BNB', symbol: 'BNB' },
  ripple: { coin_name: 'XRP', symbol: 'XRP' },
  'usd-coin': { coin_name: 'USD Coin', symbol: 'USDC' },
  solana: { coin_name: 'Solana', symbol: 'SOL' },
  tron: { coin_name: 'TRON', symbol: 'TRX' },
  dogecoin: { coin_name: 'Dogecoin', symbol: 'DOGE' },
  cardano: { coin_name: 'Cardano', symbol: 'ADA' },
}

function extractItems<T>(response: unknown): T[] {
  if (Array.isArray(response)) {
    return response as T[]
  }

  if (response && typeof response === 'object') {
    const result = response as ApiResponse<T>

    if (Array.isArray(result.data)) return result.data
    if (Array.isArray(result.results)) return result.results
  }

  return []
}

// Share one pending request across component instances.
let watchlistRequest: Promise<WatchlistCoin[]> | null = null

function fetchWatchlist(): Promise<WatchlistCoin[]> {
  if (watchlistRequest) return watchlistRequest

  const request = apiClient
    .get('/watchlist/?include_analysis=false')
    .then((response) => extractItems<WatchlistCoin>(response.data))
    .finally(() => {
      if (watchlistRequest === request) {
        watchlistRequest = null
      }
    })

  watchlistRequest = request
  return request
}

function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const status = error.response?.status
    const data = error.response?.data

    if (typeof data === 'string') {
      return `HTTP ${status ?? 'Error'}: ${data}`
    }

    if (data && typeof data === 'object') {
      const details = Object.entries(data)
        .map(([key, value]) => {
          const message =
            typeof value === 'string'
              ? value
              : JSON.stringify(value)

          return `${key}: ${message}`
        })
        .join(' | ')

      return `HTTP ${status ?? 'Error'}: ${
        details || 'The server returned an error.'
      }`
    }

    return status
      ? `HTTP ${status}: ${error.message}`
      : `Network error: ${error.message}`
  }

  return error instanceof Error
    ? error.message
    : 'An unexpected error occurred.'
}

export default function Watchlist() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [coins, setCoins] = useState<WatchlistCoin[]>([])
  const [coinId, setCoinId] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [removingId, setRemovingId] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const loadWatchlist = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const watchlistData = await fetchWatchlist()
      setCoins(watchlistData)
    } catch (err: unknown) {
      setError(
        `Unable to load watchlist. ${getApiErrorMessage(err)}`,
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadWatchlist()
  }, [loadWatchlist])

  const addCoin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const value = coinId.trim().toLowerCase()

    if (!value) {
      setError('Please enter a cryptocurrency ID.')
      return
    }

    const coin = COIN_DETAILS[value]

    if (!coin) {
      setError(
        'Cryptocurrency not supported yet. Try bitcoin, ethereum, tether, solana or dogecoin.',
      )
      return
    }

    setSaving(true)
    setError('')
    setMessage('')

    try {
      await apiClient.post('/watchlist/', {
        coin_id: value,
        coin_name: coin.coin_name,
        symbol: coin.symbol,
      })

      setCoinId('')
      setMessage(
        `${coin.coin_name} (${coin.symbol}) added successfully!`,
      )

      await loadWatchlist()
    } catch (err: unknown) {
      setError(
        `Unable to add cryptocurrency. ${getApiErrorMessage(err)}`,
      )
    } finally {
      setSaving(false)
    }
  }

  const removeCoin = async (id: number) => {
    setRemovingId(id)
    setError('')
    setMessage('')

    try {
      await apiClient.delete(`/watchlist/${id}/`)

      setCoins((current) =>
        current.filter((coin) => coin.id !== id),
      )

      setMessage('Cryptocurrency removed successfully.')
    } catch (err: unknown) {
      setError(
        `Unable to remove cryptocurrency. ${getApiErrorMessage(err)}`,
      )
    } finally {
      setRemovingId(null)
    }
  }

  const formatCurrency = (value?: number) => {
    if (typeof value !== 'number' || !Number.isFinite(value)) {
      return '—'
    }

    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      maximumFractionDigits: value < 1 ? 6 : 2,
    }).format(value)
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
              <p className="text-sm font-medium text-emerald-400">
                Personalized Crypto Tracking
              </p>

              <h1 className="mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
                My Watchlist
              </h1>

              <p className="mt-2 text-sm text-slate-400">
                Track and manage the cryptocurrencies you want to follow.
              </p>
            </section>

            {/* Statistics */}
            <section className="grid gap-4 sm:grid-cols-2">

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-400">
                    Saved Cryptocurrencies
                  </p>
                  <Star size={20} className="text-emerald-400" />
                </div>

                <p className="mt-4 text-2xl font-bold">
                  {coins.length}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Your tracked digital assets
                </p>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-400">
                    Data Source
                  </p>
                  <Activity size={20} className="text-emerald-400" />
                </div>

                <p className="mt-4 text-xl font-bold">
                  Django API
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Connected backend service
                </p>
              </div>
            </section>

            {/* Add cryptocurrency */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 sm:p-6">

              <div className="flex items-center gap-3">
                <div className="rounded-lg bg-emerald-500/10 p-2 text-emerald-400">
                  <Plus size={20} />
                </div>

                <div>
                  <h2 className="text-lg font-semibold">
                    Add a Cryptocurrency
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">
                    Enter a supported coin ID to add it to your watchlist.
                  </p>
                </div>
              </div>

              <form
                onSubmit={addCoin}
                className="mt-6 flex flex-col gap-3 sm:flex-row"
              >
                <input
                  type="text"
                  value={coinId}
                  onChange={(event) => setCoinId(event.target.value)}
                  placeholder="Enter coin ID, e.g. bitcoin"
                  aria-label="Cryptocurrency ID"
                  className="min-w-0 flex-1 rounded-lg border border-slate-800 bg-slate-950 px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/10"
                />

                <button
                  type="submit"
                  disabled={saving || !coinId.trim()}
                  className="flex items-center justify-center gap-2 rounded-lg bg-emerald-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {saving ? (
                    <RefreshCw size={16} className="animate-spin" />
                  ) : (
                    <Plus size={16} />
                  )}
                  {saving ? 'Adding...' : 'Add to Watchlist'}
                </button>
              </form>

              {/* Error */}
              {error && (
                <div
                  role="alert"
                  className="mt-4 break-words rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400"
                >
                  <p className="font-semibold">Request failed</p>
                  <p className="mt-1">{error}</p>
                </div>
              )}

              {/* Success */}
              {message && (
                <div
                  role="status"
                  className="mt-4 rounded-lg border border-emerald-500/20 bg-emerald-500/5 p-3 text-sm text-emerald-400"
                >
                  {message}
                </div>
              )}
            </section>

            {/* Saved cryptocurrencies */}
            <section className="rounded-xl border border-slate-800 bg-slate-900 p-5 sm:p-6">

              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h2 className="text-lg font-semibold">
                    Saved Coins
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">
                    Your selected cryptocurrencies and their current prices.
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => void loadWatchlist()}
                  disabled={loading}
                  className="flex items-center justify-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm font-medium text-slate-300 transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <RefreshCw
                    size={15}
                    className={loading ? 'animate-spin' : ''}
                  />
                  {loading ? 'Loading...' : 'Refresh'}
                </button>
              </div>

              <div className="mt-6">
                {loading ? (
                  <div className="flex h-48 items-center justify-center rounded-lg border border-dashed border-slate-700">
                    <div className="text-center">
                      <RefreshCw
                        size={25}
                        className="mx-auto animate-spin text-emerald-400"
                      />
                      <p className="mt-3 text-sm text-slate-400">
                        Loading your watchlist...
                      </p>
                    </div>
                  </div>
                ) : coins.length === 0 ? (
                  <div className="flex h-56 items-center justify-center rounded-lg border border-dashed border-slate-700">
                    <div className="text-center">
                      <Star
                        size={28}
                        className="mx-auto text-slate-600"
                      />
                      <p className="mt-3 text-sm text-slate-400">
                        Your watchlist is empty.
                      </p>
                      <p className="mt-1 text-xs text-slate-600">
                        Add a cryptocurrency above to get started.
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="overflow-x-auto rounded-lg border border-slate-800">
                    <table className="w-full min-w-[600px] text-left text-sm">

                      <thead className="border-b border-slate-800 bg-slate-950/70 text-xs uppercase tracking-wider text-slate-500">
                        <tr>
                          <th className="px-5 py-4">
                            Cryptocurrency
                          </th>
                          <th className="px-5 py-4 text-right">
                            Current Price
                          </th>
                          <th className="px-5 py-4 text-right">
                            Action
                          </th>
                        </tr>
                      </thead>

                      <tbody className="divide-y divide-slate-800/70">
                        {coins.map((coin) => (
                          <tr
                            key={coin.id}
                            className="transition hover:bg-slate-800/30"
                          >
                            <td className="px-5 py-4">
                              <div className="flex items-center gap-3">
                                {coin.image ? (
                                  <img
                                    src={coin.image}
                                    alt=""
                                    className="h-9 w-9 rounded-full bg-slate-800 object-cover"
                                    loading="lazy"
                                  />
                                ) : (
                                  <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-800 text-xs font-semibold text-slate-400">
                                    {(coin.symbol ?? '?')
                                      .slice(0, 3)
                                      .toUpperCase()}
                                  </div>
                                )}

                                <div>
                                  <p className="font-semibold text-slate-200">
                                    {coin.coin_name ??
                                      coin.name ??
                                      coin.cryptocurrency ??
                                      coin.coin_id ??
                                      'Cryptocurrency'}
                                  </p>

                                  {coin.symbol && (
                                    <p className="mt-0.5 text-xs uppercase text-slate-500">
                                      {coin.symbol}
                                    </p>
                                  )}
                                </div>
                              </div>
                            </td>

                            <td className="px-5 py-4 text-right font-medium tabular-nums text-slate-200">
                              {formatCurrency(coin.current_price)}
                            </td>

                            <td className="px-5 py-4 text-right">
                              <button
                                type="button"
                                onClick={() => void removeCoin(coin.id)}
                                disabled={removingId === coin.id}
                                className="inline-flex items-center gap-2 rounded-lg border border-red-500/30 px-3 py-2 text-xs font-medium text-red-400 transition hover:bg-red-500/10 disabled:cursor-not-allowed disabled:opacity-50"
                              >
                                {removingId === coin.id ? (
                                  <RefreshCw
                                    size={14}
                                    className="animate-spin"
                                  />
                                ) : (
                                  <Trash2 size={14} />
                                )}

                                {removingId === coin.id
                                  ? 'Removing...'
                                  : 'Remove'}
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>

                    </table>
                  </div>
                )}
              </div>

              {!loading && (
                <p className="mt-4 text-xs text-slate-500">
                  Showing {coins.length} saved cryptocurrencies.
                </p>
              )}
            </section>

            {/* Footer */}
            <footer className="flex flex-col gap-2 border-t border-slate-800 py-6 text-xs text-slate-600 sm:flex-row sm:items-center sm:justify-between">
              <p>CryptoVision AI</p>
              <div className="flex items-center gap-2">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                <p>Your personalized cryptocurrency watchlist</p>
              </div>
            </footer>

          </div>
        </main>
      </div>
    </div>
  )
}
