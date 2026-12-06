
import apiClient from './api'

import type {
  PortfolioInsightsResponse,
  PortfolioSummaryResponse,
  PortfolioAnalyticsResponse,
} from '../types/portfolio'

export interface Portfolio {
  id: number
  name: string
  description: string
  holdings: Array<{
    id: number
    coin_id: string
    coin_name: string
    symbol: string
    quantity: string
    buy_price: string
    buy_date: string
    created_at: string
  }>
  created_at: string
  updated_at: string
}

export interface PortfolioInput {
  name: string
  description?: string
}

export interface PortfolioHoldingInput {
  coin_id: string
  coin_name: string
  symbol: string
  quantity: number
  buy_price: number
  buy_date: string
}

export const getPortfolios = async (): Promise<Portfolio[]> => {
  const response = await apiClient.get<Portfolio[]>('/portfolio/')
  return response.data
}

export const createPortfolio = async (
  data: PortfolioInput,
): Promise<Portfolio> => {
  const response = await apiClient.post<Portfolio>('/portfolio/', data)
  return response.data
}

export const updatePortfolio = async (
  portfolioId: number,
  data: PortfolioInput,
): Promise<Portfolio> => {
  const response = await apiClient.patch<Portfolio>(
    `/portfolio/${portfolioId}/`,
    data,
  )
  return response.data
}

export const deletePortfolio = async (
  portfolioId: number,
): Promise<void> => {
  await apiClient.delete(`/portfolio/${portfolioId}/`)
}

export const addPortfolioHolding = async (
  portfolioId: number,
  data: PortfolioHoldingInput,
) => {
  const response = await apiClient.post(
    `/portfolio/${portfolioId}/holdings/`,
    data,
  )
  return response.data
}

export const deletePortfolioHolding = async (
  portfolioId: number,
  holdingId: number,
): Promise<void> => {
  await apiClient.delete(
    `/portfolio/${portfolioId}/holdings/${holdingId}/`,
  )
}

export const getPortfolioInsights = async (
  portfolioId: number,
): Promise<PortfolioInsightsResponse> => {
  const response = await apiClient.get<PortfolioInsightsResponse>(
    `/portfolio/${portfolioId}/insights/`,
  )
  return response.data
}

export const getPortfolioSummary = async (
  portfolioId: number,
): Promise<PortfolioSummaryResponse> => {
  const response = await apiClient.get<PortfolioSummaryResponse>(
    `/portfolio/${portfolioId}/summary/`,
  )
  return response.data
}

export const getPortfolioAnalytics = async (
  portfolioId: number,
): Promise<PortfolioAnalyticsResponse> => {
  const response = await apiClient.get<PortfolioAnalyticsResponse>(
    `/portfolio/${portfolioId}/analytics/`,
  )
  return response.data
}
