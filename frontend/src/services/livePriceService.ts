import apiClient from './api'

export interface LiveCryptoPrice {
  current_price: number
  price_change_24h: number
  market_cap: number | null
  market_cap_rank: number | null
  total_volume: number
  source: string
}

export interface LiveCryptoPricesResponse {
  status: 'success' | 'error'
  data?: Record<string, LiveCryptoPrice>
  timestamp?: number
  message?: string
  details?: string
}

export const getLiveCryptoPrices = async (
  coinIds: string[],
): Promise<LiveCryptoPricesResponse> => {
  if (coinIds.length === 0) {
    throw new Error(
      'At least one cryptocurrency ID is required.',
    )
  }

  const response =
    await apiClient.get<LiveCryptoPricesResponse>(
      '/live-prices/',
      {
        params: {
          coins: coinIds.join(','),
        },
      },
    )

  return response.data
}