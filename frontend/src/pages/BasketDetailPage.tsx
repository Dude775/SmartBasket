import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getBasket } from '../api/baskets'
import { getProduct } from '../api/products'
import type { Basket } from '../types/basket'
import type { Product } from '../types/product'

function formatDate(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  return d.toLocaleDateString('he-IL', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export default function BasketDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [basket, setBasket] = useState<Basket | null>(null)
  const [productNames, setProductNames] = useState<Record<string, string>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    getBasket(id)
      .then(async (data) => {
        setBasket(data)
        // Fetch product names in parallel
        const nameEntries = await Promise.all(
          data.items.map(async (item) => {
            try {
              const product: Product = await getProduct(item.product_id)
              return [item.product_id, product.name] as [string, string]
            } catch {
              return [item.product_id, item.product_id] as [string, string]
            }
          })
        )
        setProductNames(Object.fromEntries(nameEntries))
        setLoading(false)
      })
      .catch(() => {
        setError('הסל לא נמצא')
        setLoading(false)
      })
  }, [id])

  if (loading) return <p className="text-center text-gray-400 py-16">טוען...</p>
  if (error || !basket) {
    return (
      <div className="text-center py-16">
        <p className="text-red-600 mb-4">{error ?? 'שגיאה בטעינה'}</p>
        <button onClick={() => navigate('/baskets')} className="text-blue-600 hover:underline text-sm">
          חזור לרשימה
        </button>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <div className="flex items-center gap-3">
        <button
          onClick={() => navigate('/baskets')}
          className="text-gray-400 hover:text-gray-600 text-sm"
        >
          ← חזור
        </button>
        <h2 className="text-2xl font-bold text-gray-800">פרטי סל</h2>
      </div>

      <div className="bg-white rounded-xl shadow p-4">
        <div className="flex items-center justify-between mb-4 pb-3 border-b border-gray-100">
          <div>
            <p className="text-sm text-gray-500">{formatDate(basket.saved_at)}</p>
            <p className="text-sm text-gray-400">{basket.items.length} מוצרים</p>
          </div>
          <span className={`text-xs px-2 py-0.5 rounded-full ${
            basket.status === 'saved'
              ? 'bg-green-100 text-green-700'
              : 'bg-yellow-100 text-yellow-700'
          }`}>
            {basket.status === 'saved' ? 'שמור' : 'טיוטה'}
          </span>
        </div>

        <ul className="space-y-2">
          {basket.items.map((item, idx) => (
            <li key={idx} className="flex items-center justify-between py-1.5 border-b border-gray-50 last:border-0">
              <span className="text-sm text-gray-800">
                {productNames[item.product_id] ?? item.product_id}
              </span>
              <span className="text-sm font-medium text-gray-600">×{item.quantity}</span>
            </li>
          ))}
        </ul>
      </div>

      <button
        onClick={() => navigate(`/dashboard?basket_id=${basket._id}`)}
        className="w-full bg-green-600 text-white font-semibold py-2.5 rounded-lg hover:bg-green-700"
      >
        השווה מחירים לסל זה
      </button>
    </div>
  )
}
