import apiClient from './client'

export interface ChainResult {
  chain: string
  display_name: string
  total: number
  cheapest: boolean
}

export interface PriceItem {
  product_id: string
  product_name: string
  quantity: number
  prices: Record<string, number>
  cheapest_chain: string | null
}

export interface CompareResponse {
  basket_id: string
  item_count: number
  chains: ChainResult[]
  items: PriceItem[]
}

export async function comparePrices(basketId: string): Promise<CompareResponse> {
  const response = await apiClient.get<CompareResponse>('/prices/compare', {
    params: { basket_id: basketId },
  })
  return response.data
}
