import apiClient from './client'
import type { Product } from '../types/product'

export async function searchProducts(q: string, limit = 10): Promise<Product[]> {
  const response = await apiClient.get<{ products: Product[] }>('/products', {
    params: { q, limit },
  })
  return response.data.products
}

export async function getProduct(id: string): Promise<Product> {
  const response = await apiClient.get<Product>(`/products/${id}`)
  return response.data
}
