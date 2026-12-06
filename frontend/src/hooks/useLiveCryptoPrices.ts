import { useCallback, useEffect, useState } from 'react'
import { getLiveCryptoPrices } from '../services/livePriceService'

export interface LiveCryptoPrice {
  current_price: number
  price_change_24h: number
  market_cap: number | null
  market_cap_rank: number | null
  total_volume: number
  source: string
}

interface LiveCryptoPricesResponse {
  status: 'success' | 'error'
  data?: Record<string, LiveCryptoPrice>
  timestamp?: number
  message?: string
  details?: string
}

interface UseLiveCryptoPricesResult {
  prices: Record<string, LiveCryptoPrice>
  loading: boolean
  error: string
  lastUpdated: Date | null
  refresh: () => Promise<void>
}

const AUTO_REFRESH_INTERVAL = 60 * 1000

export const useLiveCryptoPrices = (
  coinIds: string[],
): UseLiveCryptoPricesResult => {
  const [prices, setPrices] = useState<
    Record<string, LiveCryptoPrice>
  >({})

  const [loading, setLoading] = useState(true)

  const [error, setError] = useState('')

  const [lastUpdated, setLastUpdated] =
    useState<Date | null>(null)

  const refresh = useCallback(async () => {
    if (coinIds.length === 0) {
      setPrices({})
      setLoading(false)
      setError('')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response =
        (await getLiveCryptoPrices(
          coinIds,
        )) as LiveCryptoPricesResponse

      if (response.status !== 'success') {
        throw new Error(
          response.message ??
            'Unable to fetch live cryptocurrency prices.',
        )
      }

      setPrices(response.data ?? {})
      setLastUpdated(
        response.timestamp
          ? new Date(response.timestamp * 1000)
          : new Date(),
      )
    } catch (err) {
      console.error(
        'Live cryptocurrency prices failed:',
        err,
      )

      setError(
        err instanceof Error
          ? err.message
          : 'Unable to fetch live cryptocurrency prices.',
      )
    } finally {
      setLoading(false)
    }
  }, [coinIds.join(',')])

  useEffect(() => {
    let cancelled = false

    const loadPrices = async () => {
      if (cancelled) {
        return
      }

      await refresh()
    }

    loadPrices()

    const intervalId = window.setInterval(() => {
      loadPrices()
    }, AUTO_REFRESH_INTERVAL)

    return () => {
      cancelled = true
      window.clearInterval(intervalId)
    }
  }, [refresh])

  return {
    prices,
    loading,
    error,
    lastUpdated,
    refresh,
  }
}