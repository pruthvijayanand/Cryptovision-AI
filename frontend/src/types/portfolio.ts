export interface PortfolioPerformancePoint {
  id: number
  total_value: string
  total_invested: string
  profit_loss: string
  profit_loss_percentage: string
  recorded_at: string
}

export interface PortfolioHoldingSummary {
  id: number

  coin_id: string
  coin_name: string
  symbol: string

  quantity: string
  buy_price: string
  current_price: string

  invested_value: number
  current_value: number
  profit_loss: number
  profit_loss_percent: number

  allocation_percent: number
}

export interface PortfolioSummary {
  total_invested: number
  current_value: number
  profit_loss: number
  profit_loss_percent: number
}

export interface PortfolioSummaryResponse {
  status: 'success' | 'error'

  portfolio: {
    id: number
    name: string
  }

  summary: PortfolioSummary

  holdings: PortfolioHoldingSummary[]

  risk_analysis?: {
    concentration?: unknown
    diversification?: unknown
    overall_risk?: unknown
    assets?: unknown[]
    asset_ranking?: unknown
    risk_contributors?: unknown
    portfolio_health?: unknown
    portfolio_insights?: unknown
    portfolio_recommendation?: unknown
  }
}

export interface PortfolioAnalyticsResponse {
  status: 'success' | 'error'

  portfolio: {
    id: number
    name: string
    description: string
  }

  performance: {
    total_invested: number
    total_value: number
    profit_loss: number
    profit_loss_percentage: number
  }

  holdings: PortfolioHoldingSummary[]

  risk: {
    asset_count: number

    largest_asset: {
      coin_id: string
      symbol: string
      allocation_percentage: number
    }

    largest_allocation_percentage: number
    concentration_level: string
    diversification_score: number

    historical_volatility: {
      status: string
      data?: {
        historical_volatility?: number
        volatility_level?: string
      }
    }

    maximum_drawdown: {
      status: string
      data?: {
        maximum_drawdown_percentage?: number
      }
    }

    risk_trend: {
      status: string
      data?: {
        risk_trend?: string
      }
    }

    risk_contributors: {
      status: string
      data?: {
        contributors?: Array<{
          coin_id: string
          coin_name: string
          symbol: string
          allocation_percentage: number
          historical_volatility: number
          risk_contribution: number
          risk_contribution_percentage: number
          risk_level: string
        }>
      }
    }

    health: {
      status: string
      data?: {
        health_score?: number
        health_level?: string
      }
    }
  }

  performance_history: PortfolioPerformancePoint[]
}

export interface PortfolioInsight {
  type: string
  severity: 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO'
  title: string
  message: string
  priority: number
}

export interface PortfolioInsightsResponse {
  status: 'success' | 'error'

  portfolio_id: number
  portfolio_name: string

  data: {
    summary: string

    key_insight: PortfolioInsight | null

    insight_count: number

    severity_summary: {
      high: number
      medium: number
      low: number
      info: number
    }

    generated_at: string

    insights: PortfolioInsight[]
  }
}