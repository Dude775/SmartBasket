export interface BasketItem {
  product_id: string
  quantity: number
}

export interface Basket {
  _id: string
  household_id: string
  status: 'draft' | 'saved'
  items: BasketItem[]
  saved_at: string | null
}

export interface TemplateItem {
  product_name: string
  quantity: number
}

export interface Template {
  id: string
  name: string
  description: string
  items: TemplateItem[]
}
