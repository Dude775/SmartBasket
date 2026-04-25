import apiClient from './client'
import type { Basket, BasketItem, Template } from '../types/basket'

export async function createBasket(items: BasketItem[]): Promise<Basket> {
  const response = await apiClient.post<Basket>('/baskets', { items, save: true })
  return response.data
}

export async function getBaskets(): Promise<{ baskets: Basket[]; total: number }> {
  const response = await apiClient.get<{ baskets: Basket[]; total: number }>('/baskets')
  return response.data
}

export async function getBasket(id: string): Promise<Basket> {
  const response = await apiClient.get<Basket>(`/baskets/${id}`)
  return response.data
}

export async function deleteBasket(id: string): Promise<void> {
  await apiClient.delete(`/baskets/${id}`)
}

export async function getTemplates(): Promise<Template[]> {
  const response = await apiClient.get<{ templates: Template[] }>('/baskets/templates')
  return response.data.templates
}
