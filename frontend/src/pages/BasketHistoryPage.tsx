import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getBaskets, deleteBasket } from '../api/baskets'
import type { Basket } from '../types/basket'

function formatDate(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  return d.toLocaleDateString('he-IL', { day: 'numeric', month: 'long', year: 'numeric' })
}

export default function BasketHistoryPage() {
  const navigate = useNavigate()
  const [baskets, setBaskets] = useState<Basket[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchBaskets = () => {
    setLoading(true)
    getBaskets()
      .then((data) => {
        setBaskets(data.baskets)
        setLoading(false)
      })
      .catch(() => {
        setError('שגיאה בטעינת הסלים')
        setLoading(false)
      })
  }

  useEffect(() => {
    fetchBaskets()
  }, [])

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (!confirm('למחוק את הסל?')) return
    try {
      await deleteBasket(id)
      setBaskets((prev) => prev.filter((b) => b._id !== id))
    } catch {
      alert('שגיאה במחיקת הסל')
    }
  }

  if (loading) {
    return <p className="text-center text-gray-400 py-16">טוען...</p>
  }

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-800">היסטוריית סלים</h2>
        <button
          onClick={() => navigate('/basket/new')}
          className="bg-blue-600 text-white text-sm font-semibold px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          + סל חדש
        </button>
      </div>

      {error && <p className="text-red-600 text-sm text-center">{error}</p>}

      {baskets.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-gray-400 mb-4">אין סלים עדיין</p>
          <button
            onClick={() => navigate('/basket/new')}
            className="text-blue-600 hover:underline text-sm"
          >
            צור סל ראשון
          </button>
        </div>
      ) : (
        <ul className="space-y-2">
          {baskets.map((basket) => (
            <li
              key={basket._id}
              onClick={() => navigate(`/baskets/${basket._id}`)}
              className="bg-white rounded-xl shadow p-4 cursor-pointer hover:shadow-md transition-shadow flex items-center justify-between"
            >
              <div>
                <p className="font-medium text-gray-800">
                  {basket.items.length} מוצרים
                </p>
                <p className="text-sm text-gray-400">{formatDate(basket.saved_at)}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  basket.status === 'saved'
                    ? 'bg-green-100 text-green-700'
                    : 'bg-yellow-100 text-yellow-700'
                }`}>
                  {basket.status === 'saved' ? 'שמור' : 'טיוטה'}
                </span>
                <button
                  onClick={(e) => handleDelete(basket._id, e)}
                  className="text-gray-300 hover:text-red-400 text-sm"
                >
                  ✕
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
