
import { useCallback, useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  Brain,
  ChartCandlestick,
  LayoutDashboard,
  LogOut,
  Plus,
  RefreshCw,
  ShieldAlert,
  Star,
  Trash2,
  Wallet,
} from 'lucide-react'

import { useAuth } from '../hooks/useAuth'
import {
  getPortfolios,
  createPortfolio,
  deletePortfolio,
  addPortfolioHolding,
  deletePortfolioHolding,
  getPortfolioSummary,
} from '../services/portfolioService'

import type {
  PortfolioSummaryResponse,
} from '../types/portfolio'

import type {
  Portfolio,
} from '../services/portfolioService'

const navigation = [
  { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { label: 'Markets', path: '/markets', icon: ChartCandlestick },
  { label: 'Watchlist', path: '/watchlist', icon: Star },
  { label: 'Portfolio', path: '/portfolio', icon: Wallet },
  { label: 'AI Insights', path: '/ai-insights', icon: Brain },
  { label: 'Risk Analysis', path: '/risk-analysis', icon: ShieldAlert },
]

const formatCurrency = (value: number) =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(value)

const formatNumber = (value: number) =>
  new Intl.NumberFormat('en-US', {
    maximumFractionDigits: 8,
  }).format(value)

export default function PortfolioPage() {
  const navigate = useNavigate()
  const location = useLocation()
  const { logout } = useAuth()

  const [portfolios, setPortfolios] = useState<Portfolio[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [summary, setSummary] =
    useState<PortfolioSummaryResponse | null>(null)

  const [loading, setLoading] = useState(true)
  const [actionLoading, setActionLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [showPortfolioForm, setShowPortfolioForm] = useState(false)
  const [showHoldingForm, setShowHoldingForm] = useState(false)

  const [portfolioName, setPortfolioName] = useState('')
  const [portfolioDescription, setPortfolioDescription] = useState('')

  const [holdingForm, setHoldingForm] = useState({
    coin_id: '',
    coin_name: '',
    symbol: '',
    quantity: '',
    buy_price: '',
    buy_date: new Date().toISOString().slice(0, 10),
  })

  const selectedPortfolio =
    portfolios.find((portfolio) => portfolio.id === selectedId) ?? null

  const loadPortfolioData = useCallback(async (preferredId?: number) => {
    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const items = await getPortfolios()
      setPortfolios(items)

      const nextId =
        preferredId && items.some((item) => item.id === preferredId)
          ? preferredId
          : selectedId && items.some((item) => item.id === selectedId)
            ? selectedId
            : items[0]?.id ?? null

      setSelectedId(nextId)

      if (!nextId) {
        setSummary(null)
        return
      }

      const portfolio = items.find((item) => item.id === nextId)

      if (!portfolio || portfolio.holdings.length === 0) {
        setSummary(null)
        return
      }

      try {
        const result = await getPortfolioSummary(nextId)
        setSummary(result)
      } catch (summaryError) {
        console.error('Portfolio summary request failed:', summaryError)
        setSummary(null)
      }
    } catch (loadError) {
      console.error('Portfolio loading failed:', loadError)
      setError('Unable to load your portfolios. Please try again.')
    } finally {
      setLoading(false)
    }
  }, [selectedId])

  useEffect(() => {
    void loadPortfolioData()
  }, [loadPortfolioData])

  const handleCreatePortfolio = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault()

    if (!portfolioName.trim()) {
      setError('Please enter a portfolio name.')
      return
    }

    setActionLoading(true)
    setError('')

    try {
      const created = await createPortfolio({
        name: portfolioName.trim(),
        description: portfolioDescription.trim(),
      })

      setPortfolioName('')
      setPortfolioDescription('')
      setShowPortfolioForm(false)
      setSuccess('Portfolio created successfully.')
      await loadPortfolioData(created.id)
    } catch (createError) {
      console.error('Portfolio creation failed:', createError)
      setError('Unable to create portfolio. Check your details and try again.')
    } finally {
      setActionLoading(false)
    }
  }

  const handleDeletePortfolio = async () => {
    if (!selectedPortfolio) return

    const confirmed = window.confirm(
      `Delete "${selectedPortfolio.name}" and its holdings? This cannot be undone.`,
    )

    if (!confirmed) return

    setActionLoading(true)
    setError('')

    try {
      await deletePortfolio(selectedPortfolio.id)
      setSuccess('Portfolio deleted successfully.')
      setSummary(null)
      await loadPortfolioData()
    } catch (deleteError) {
      console.error('Portfolio deletion failed:', deleteError)
      setError('Unable to delete this portfolio.')
    } finally {
      setActionLoading(false)
    }
  }

  const handleAddHolding = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault()

    if (!selectedPortfolio) return

    const quantity = Number(holdingForm.quantity)
    const buyPrice = Number(holdingForm.buy_price)

    if (
      !holdingForm.coin_id.trim() ||
      !holdingForm.coin_name.trim() ||
      !holdingForm.symbol.trim() ||
      !Number.isFinite(quantity) ||
      quantity <= 0 ||
      !Number.isFinite(buyPrice) ||
      buyPrice <= 0 ||
      !holdingForm.buy_date
    ) {
      setError('Enter valid cryptocurrency and purchase details.')
      return
    }

    setActionLoading(true)
    setError('')

    try {
      await addPortfolioHolding(selectedPortfolio.id, {
        coin_id: holdingForm.coin_id.trim().toLowerCase(),
        coin_name: holdingForm.coin_name.trim(),
        symbol: holdingForm.symbol.trim().toUpperCase(),
        quantity,
        buy_price: buyPrice,
        buy_date: holdingForm.buy_date,
      })

      setHoldingForm({
        coin_id: '',
        coin_name: '',
        symbol: '',
        quantity: '',
        buy_price: '',
        buy_date: new Date().toISOString().slice(0, 10),
      })

      setShowHoldingForm(false)
      setSuccess('Holding added successfully.')
      await loadPortfolioData(selectedPortfolio.id)
    } catch (addError) {
      console.error('Adding holding failed:', addError)
      setError('Unable to add holding. Verify the coin and purchase details.')
    } finally {
      setActionLoading(false)
    }
  }

  const handleDeleteHolding = async (holdingId: number) => {
    if (!selectedPortfolio) return

    if (!window.confirm('Remove this holding from your portfolio?')) return

    setActionLoading(true)
    setError('')

    try {
      await deletePortfolioHolding(selectedPortfolio.id, holdingId)
      setSuccess('Holding removed successfully.')
      await loadPortfolioData(selectedPortfolio.id)
    } catch (deleteError) {
      console.error('Removing holding failed:', deleteError)
      setError('Unable to remove this holding.')
    } finally {
      setActionLoading(false)
    }
  }

  const holdings = selectedPortfolio?.holdings ?? []
  const summaryData = summary?.summary

  const totalInvested = Number(summaryData?.total_invested ?? 0)
  const currentValue = Number(summaryData?.current_value ?? 0)
  const profitLoss = Number(summaryData?.profit_loss ?? 0)
  const profitPercent = Number(summaryData?.profit_loss_percent ?? 0)

  return (
    <div className="min-h-screen bg-slate-950 text-white">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 border-r border-slate-800 bg-slate-900 lg:block">
        <div className="flex h-16 items-center border-b border-slate-800 px-5">
          <div>
            <p className="text-lg font-bold">CryptoVision</p>
            <p className="text-xs text-emerald-400">AI Platform</p>
          </div>
        </div>

        <nav className="space-y-1 p-4">
          {navigation.map(({ label, path, icon: Icon }) => {
            const active = location.pathname === path

            return (
              <button
                key={path}
                type="button"
                onClick={() => navigate(path)}
                className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm transition ${
                  active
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
            className="flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm text-red-400 hover:bg-red-500/10"
          >
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </aside>

      <main className="min-h-screen lg:ml-64">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-800 bg-slate-950/90 px-5 py-4 backdrop-blur md:px-8">
          <div>
            <p className="text-xs font-medium uppercase tracking-widest text-emerald-400">
              Asset management
            </p>
            <h1 className="mt-1 text-xl font-bold md:text-2xl">My Portfolio</h1>
          </div>

          <button
            type="button"
            onClick={() => void loadPortfolioData(selectedId ?? undefined)}
            disabled={loading || actionLoading}
            className="flex items-center gap-2 rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 transition hover:border-emerald-500/50 hover:text-emerald-400 disabled:opacity-50"
          >
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </header>

        <div className="space-y-6 p-4 md:p-8">
          <section className="relative overflow-hidden rounded-2xl border border-emerald-500/20 bg-gradient-to-br from-emerald-500/10 via-slate-900 to-slate-900 p-6 md:p-8">
            <div className="pointer-events-none absolute -right-10 -top-16 h-56 w-56 rounded-full bg-emerald-500/10 blur-3xl" />

            <div className="relative flex flex-col justify-between gap-5 md:flex-row md:items-center">
              <div>
                <div className="flex items-center gap-2 text-sm text-emerald-400">
                  <Wallet size={17} />
                  Portfolio overview
                </div>
                <h2 className="mt-3 text-2xl font-bold md:text-3xl">
                  Manage your crypto assets
                </h2>
                <p className="mt-2 max-w-xl text-sm text-slate-400">
                  Track your investments, monitor holdings and understand your portfolio performance.
                </p>
              </div>

              <button
                type="button"
                onClick={() => setShowPortfolioForm((value) => !value)}
                className="flex shrink-0 items-center justify-center gap-2 rounded-lg bg-emerald-500 px-4 py-3 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
              >
                <Plus size={18} />
                New portfolio
              </button>
            </div>
          </section>

          {error && (
            <div role="alert" className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
              {error}
            </div>
          )}

          {success && (
            <div role="status" className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-300">
              {success}
            </div>
          )}

          {showPortfolioForm && (
            <form onSubmit={handleCreatePortfolio} className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
              <h3 className="font-semibold">Create a portfolio</h3>

              <div className="grid gap-3 md:grid-cols-2">
                <input
                  value={portfolioName}
                  onChange={(event) => setPortfolioName(event.target.value)}
                  placeholder="Portfolio name"
                  maxLength={100}
                  required
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-3 text-sm outline-none focus:border-emerald-500"
                />

                <input
                  value={portfolioDescription}
                  onChange={(event) => setPortfolioDescription(event.target.value)}
                  placeholder="Description (optional)"
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-3 text-sm outline-none focus:border-emerald-500"
                />
              </div>

              <div className="flex gap-2">
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 disabled:opacity-50"
                >
                  {actionLoading ? 'Creating...' : 'Create portfolio'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowPortfolioForm(false)}
                  className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}

          <section className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h3 className="font-semibold">Your portfolios</h3>
              <p className="mt-1 text-xs text-slate-500">
                Select a portfolio to view its assets.
              </p>
            </div>

            <select
              value={selectedId ?? ''}
              onChange={(event) => {
                const id = Number(event.target.value)
                setSelectedId(id)
                void loadPortfolioData(id)
              }}
              disabled={loading || portfolios.length === 0}
              className="min-w-52 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-white outline-none focus:border-emerald-500"
            >
              {portfolios.length === 0 ? (
                <option value="">No portfolios yet</option>
              ) : (
                portfolios.map((portfolio) => (
                  <option key={portfolio.id} value={portfolio.id}>
                    {portfolio.name}
                  </option>
                ))
              )}
            </select>
          </section>

          {loading ? (
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-10 text-center text-sm text-slate-400">
              Loading your portfolio...
            </div>
          ) : !selectedPortfolio ? (
            <div className="rounded-xl border border-dashed border-slate-700 bg-slate-900/50 p-10 text-center">
              <Wallet className="mx-auto text-emerald-400" size={32} />
              <h3 className="mt-4 font-semibold">No portfolio created yet</h3>
              <p className="mt-2 text-sm text-slate-400">
                Create your first portfolio to start tracking your crypto assets.
              </p>
              <button
                type="button"
                onClick={() => setShowPortfolioForm(true)}
                className="mt-5 rounded-lg bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-slate-950"
              >
                Create portfolio
              </button>
            </div>
          ) : (
            <>
              <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                  <div className="flex items-center justify-between text-sm text-slate-400">
                    Current value
                    <Wallet size={18} className="text-emerald-400" />
                  </div>
                  <p className="mt-4 text-2xl font-bold">
                    {summaryData ? formatCurrency(currentValue) : '--'}
                  </p>
                  <p className="mt-2 text-xs text-slate-500">Live portfolio valuation</p>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                  <div className="flex items-center justify-between text-sm text-slate-400">
                    Total invested
                    <BarChart3 size={18} className="text-blue-400" />
                  </div>
                  <p className="mt-4 text-2xl font-bold">
                    {summaryData ? formatCurrency(totalInvested) : '--'}
                  </p>
                  <p className="mt-2 text-xs text-slate-500">Original purchase value</p>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                  <div className="flex items-center justify-between text-sm text-slate-400">
                    Profit / Loss
                    {profitLoss >= 0 ? (
                      <ArrowUpRight size={19} className="text-emerald-400" />
                    ) : (
                      <ArrowDownRight size={19} className="text-red-400" />
                    )}
                  </div>
                  <p className={`mt-4 text-2xl font-bold ${
                    profitLoss >= 0 ? 'text-emerald-400' : 'text-red-400'
                  }`}>
                    {summaryData ? `${profitLoss >= 0 ? '+' : '-'}${formatCurrency(Math.abs(profitLoss))}` : '--'}
                  </p>
                  <p className="mt-2 text-xs text-slate-500">
                    {summaryData ? `${profitPercent.toFixed(2)}% overall return` : 'Awaiting valuation'}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
                  <div className="flex items-center justify-between text-sm text-slate-400">
                    Total assets
                    <Activity size={18} className="text-purple-400" />
                  </div>
                  <p className="mt-4 text-2xl font-bold">{holdings.length}</p>
                  <p className="mt-2 text-xs text-slate-500">Assets in this portfolio</p>
                </div>
              </section>

              <section className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
                <div className="flex flex-col justify-between gap-3 border-b border-slate-800 p-5 sm:flex-row sm:items-center">
                  <div>
                    <h3 className="font-semibold">{selectedPortfolio.name}</h3>
                    <p className="mt-1 text-xs text-slate-500">
                      {selectedPortfolio.description || 'Your cryptocurrency holdings'}
                    </p>
                  </div>

                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => setShowHoldingForm((value) => !value)}
                      className="flex items-center gap-2 rounded-lg bg-emerald-500 px-3 py-2 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
                    >
                      <Plus size={16} />
                      Add asset
                    </button>

                    <button
                      type="button"
                      onClick={() => void handleDeletePortfolio()}
                      disabled={actionLoading}
                      className="flex items-center gap-2 rounded-lg border border-red-500/30 px-3 py-2 text-sm text-red-400 hover:bg-red-500/10 disabled:opacity-50"
                    >
                      <Trash2 size={15} />
                      Delete
                    </button>
                  </div>
                </div>

                {showHoldingForm && (
                  <form onSubmit={handleAddHolding} className="grid gap-3 border-b border-slate-800 p-5 sm:grid-cols-2 xl:grid-cols-3">
                    <input
                      value={holdingForm.coin_id}
                      onChange={(event) => setHoldingForm({ ...holdingForm, coin_id: event.target.value })}
                      placeholder="Coin ID (e.g. bitcoin)"
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm outline-none focus:border-emerald-500"
                    />
                    <input
                      value={holdingForm.coin_name}
                      onChange={(event) => setHoldingForm({ ...holdingForm, coin_name: event.target.value })}
                      placeholder="Coin name (e.g. Bitcoin)"
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm outline-none focus:border-emerald-500"
                    />
                    <input
                      value={holdingForm.symbol}
                      onChange={(event) => setHoldingForm({ ...holdingForm, symbol: event.target.value })}
                      placeholder="Symbol (e.g. BTC)"
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm outline-none focus:border-emerald-500"
                    />
                    <input
                      type="number"
                      min="0.00000001"
                      step="any"
                      value={holdingForm.quantity}
                      onChange={(event) => setHoldingForm({ ...holdingForm, quantity: event.target.value })}
                      placeholder="Quantity"
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm outline-none focus:border-emerald-500"
                    />
                    <input
                      type="number"
                      min="0.01"
                      step="any"
                      value={holdingForm.buy_price}
                      onChange={(event) => setHoldingForm({ ...holdingForm, buy_price: event.target.value })}
                      placeholder="Purchase price (USD)"
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm outline-none focus:border-emerald-500"
                    />
                    <input
                      type="date"
                      value={holdingForm.buy_date}
                      onChange={(event) => setHoldingForm({ ...holdingForm, buy_date: event.target.value })}
                      required
                      className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-300 outline-none focus:border-emerald-500"
                    />

                    <div className="flex gap-2 sm:col-span-2 xl:col-span-3">
                      <button
                        type="submit"
                        disabled={actionLoading}
                        className="rounded-lg bg-emerald-500 px-4 py-2 text-sm font-semibold text-slate-950 disabled:opacity-50"
                      >
                        {actionLoading ? 'Adding...' : 'Save asset'}
                      </button>
                      <button
                        type="button"
                        onClick={() => setShowHoldingForm(false)}
                        className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300"
                      >
                        Cancel
                      </button>
                    </div>
                  </form>
                )}

                {holdings.length === 0 ? (
                  <div className="p-10 text-center">
                    <Wallet className="mx-auto text-slate-600" size={30} />
                    <p className="mt-3 font-medium">No assets in this portfolio</p>
                    <p className="mt-1 text-sm text-slate-500">
                      Add your first cryptocurrency holding to get started.
                    </p>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[850px] text-left text-sm">
                      <thead className="bg-slate-800/60 text-xs uppercase tracking-wide text-slate-400">
                        <tr>
                          <th className="px-5 py-4">Asset</th>
                          <th className="px-4 py-4 text-right">Quantity</th>
                          <th className="px-4 py-4 text-right">Buy price</th>
                          <th className="px-4 py-4">Purchase date</th>
                          <th className="px-4 py-4 text-right">Current value</th>
                          <th className="px-4 py-4 text-right">P/L</th>
                          <th className="px-5 py-4 text-right">Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        {holdings.map((holding) => {
                          const liveHolding = summary?.holdings?.find(
                            (item) => item.id === holding.id,
                          )

                          return (
                            <tr key={holding.id} className="border-t border-slate-800/80 transition hover:bg-slate-800/30">
                              <td className="px-5 py-4">
                                <p className="font-medium">{holding.coin_name}</p>
                                <p className="mt-1 text-xs uppercase text-slate-500">{holding.symbol}</p>
                              </td>
                              <td className="px-4 py-4 text-right text-slate-300">
                                {formatNumber(Number(holding.quantity))}
                              </td>
                              <td className="px-4 py-4 text-right text-slate-300">
                                {formatCurrency(Number(holding.buy_price))}
                              </td>
                              <td className="px-4 py-4 text-slate-400">
                                {holding.buy_date}
                              </td>
                              <td className="px-4 py-4 text-right text-slate-200">
                                {liveHolding ? formatCurrency(Number(liveHolding.current_value)) : '--'}
                              </td>
                              <td className={`px-4 py-4 text-right font-medium ${
                                Number(liveHolding?.profit_loss ?? 0) >= 0
                                  ? 'text-emerald-400'
                                  : 'text-red-400'
                              }`}>
                                {liveHolding
                                  ? formatCurrency(Number(liveHolding.profit_loss))
                                  : '--'}
                              </td>
                              <td className="px-5 py-4 text-right">
                                <button
                                  type="button"
                                  title="Remove holding"
                                  onClick={() => void handleDeleteHolding(holding.id)}
                                  disabled={actionLoading}
                                  className="rounded-md p-2 text-slate-500 transition hover:bg-red-500/10 hover:text-red-400 disabled:opacity-50"
                                >
                                  <Trash2 size={16} />
                                </button>
                              </td>
                            </tr>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            </>
          )}

          <footer className="flex flex-col gap-2 border-t border-slate-800 py-5 text-xs text-slate-600 sm:flex-row sm:items-center sm:justify-between">
            <span>CryptoVision AI</span>
            <span>Portfolio values are based on backend market data.</span>
          </footer>
        </div>
      </main>
    </div>
  )
}
