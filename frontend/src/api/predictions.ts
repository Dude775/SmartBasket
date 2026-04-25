import apiClient from './client'

export interface PredictionItem {
  product_id: string
  product_name: string
  confidence: 'high' | 'medium' | 'low'
  confidence_pct: number
  reason: string
  quantity: number
  appearance_count: number
}

export interface PredictionsResponse {
  status: 'ok' | 'insufficient_history'
  items: PredictionItem[]
  baskets_saved?: number
  baskets_required?: number
  message?: string
}

export interface InsightItem {
  product_id: string
  product_name: string
  text: string
  avg_interval_days: number | null
  appearance_count: number
  last_purchased: string
}

export async function getPredictions(): Promise<PredictionsResponse> {
  const response = await apiClient.get<PredictionsResponse>('/predictions/next')
  return response.data
}

export async function getInsights(): Promise<InsightItem[]> {
  const response = await apiClient.get<{ insights: InsightItem[] }>('/predictions/insights')
  return response.data.insights
}
