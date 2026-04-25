import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { searchProducts } from '../api/products'
import { createBasket, getTemplates } from '../api/baskets'
import type { Product } from '../types/product'
import type { Template } from '../types/basket'

interface LocalItem {
  product_id: string
  product_name: string
  quantity: number
}

export default function BasketBuilderPage() {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<Product[]>([])
  const [items, setItems] = useState<LocalItem[]>([])
  const [templates, setTemplates] = useState<Template[]>([])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [loadingTemplate, setLoadingTemplate] = useState(false)
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    getTemplates().then(setTemplates).catch(() => {})
  }, [])

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current)
    if (!query.trim()) {
      setResults([])
      return
    }
    debounceRef.current = setTimeout(() => {
      searchProducts(query, 8)
        .then(setResults)
        .catch(() => setResults([]))
    }, 300)
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current)
    }
  }, [query])

  const addProduct = (product: Product) => {
    setItems((prev) => {
      const existing = prev.find((i) => i.product_id === product._id)
      if (existing) {
        return prev.map((i) =>
          i.product_id === product._id ? { ...i, quantity: i.quantity + 1 } : i
        )
      }
      return [...prev, { product_id: product._id, product_name: product.name, quantity: 1 }]
    })
    setQuery('')
    setResults([])
  }

  const changeQty = (product_id: string, delta: number) => {
    setItems((prev) =>
      prev
        .map((i) => (i.product_id === product_id ? { ...i, quantity: i.quantity + delta } : i))
        .filter((i) => i.quantity > 0)
    )
  }

  const applyTemplate = async (template: Template) => {
    setLoadingTemplate(true)
    setError(null)
    const resolved: LocalItem[] = []
    for (const ti of template.items) {
      try {
        const found = await searchProducts(ti.product_name, 1)
        if (found.length > 0) {
          resolved.push({
            product_id: found[0]._id,
            product_name: found[0].name,
            quantity: ti.quantity,
          })
        }
      } catch {
        // skip item if not found
      }
    }
    setItems(resolved)
    setLoadingTemplate(false)
  }

  const handleSave = async () => {
    if (items.length === 0) {
      setError('הסל ריק. הוסף מוצרים לפני השמירה.')
      return
    }
    setSaving(true)
    setError(null)
    try {
      await createBasket(items.map(({ product_id, quantity }) => ({ product_id, quantity })))
      navigate('/baskets')
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { error?: string } } }
      setError(axiosError?.response?.data?.error ?? 'שגיאה בשמירת הסל.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-800">סל קניות חדש</h2>
        <button
          onClick={() => navigate('/baskets')}
          className="text-sm text-blue-600 hover:underline"
        >
          הסטוריית סלים
        </button>
      </div>

      {/* Template selection */}
      <div>
        <p className="text-sm font-medium text-gray-600 mb-2">טמפלטים מוכנים:</p>
        <div className="flex gap-2 flex-wrap">
          {templates.map((t) => (
            <button
              key={t.id}
              onClick={() => applyTemplate(t)}
              disabled={loadingTemplate}
              className="px-3 py-1.5 bg-blue-50 text-blue-700 rounded-lg text-sm font-medium hover:bg-blue-100 disabled:opacity-50"
            >
              {t.name}
            </button>
          ))}
        </div>
        {loadingTemplate && <p className="text-xs text-gray-400 mt-1">טוען טמפלט...</p>}
      </div>

      {/* Product search */}
      <div className="relative">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="חפש מוצר להוסיף..."
          className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          dir="rtl"
        />
        {results.length > 0 && (
          <ul className="absolute z-10 w-full bg-white border border-gray-200 rounded-lg shadow-lg mt-1 max-h-48 overflow-y-auto">
            {results.map((p) => (
              <li
                key={p._id}
                onClick={() => addProduct(p)}
                className="px-4 py-2 hover:bg-blue-50 cursor-pointer text-sm"
              >
                <span className="font-medium">{p.name}</span>
                <span className="text-gray-400 text-xs mr-2">{p.category}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Current items */}
      {items.length > 0 ? (
        <div className="bg-white rounded-xl shadow p-4 space-y-2">
          <p className="text-sm font-medium text-gray-600 mb-3">{items.length} מוצרים בסל</p>
          {items.map((item) => (
            <div key={item.product_id} className="flex items-center justify-between py-1 border-b border-gray-50 last:border-0">
              <span className="text-sm text-gray-800">{item.product_name}</span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => changeQty(item.product_id, -1)}
                  className="w-6 h-6 rounded-full bg-gray-100 text-gray-600 hover:bg-gray-200 text-xs font-bold"
                >
                  −
                </button>
                <span className="text-sm font-medium w-4 text-center">{item.quantity}</span>
                <button
                  onClick={() => changeQty(item.product_id, 1)}
                  className="w-6 h-6 rounded-full bg-gray-100 text-gray-600 hover:bg-gray-200 text-xs font-bold"
                >
                  +
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p className="text-gray-400 text-sm text-center py-8">הסל ריק — חפש מוצרים או בחר טמפלט</p>
      )}

      {error && <p className="text-red-600 text-sm text-center">{error}</p>}

      <button
        onClick={handleSave}
        disabled={saving || items.length === 0}
        className="w-full bg-blue-600 text-white font-semibold py-2.5 rounded-lg hover:bg-blue-700 disabled:opacity-50"
      >
        {saving ? 'שומר...' : 'שמור סל'}
      </button>
    </div>
  )
}
