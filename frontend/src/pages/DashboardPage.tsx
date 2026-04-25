import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { getPredictions, PredictionItem, PredictionsResponse } from '../api/predictions'
import { comparePrices, CompareResponse } from '../api/prices'
import { getBaskets, createBasket } from '../api/baskets'
import type { Basket } from '../types/basket'

const CONFIDENCE_LABEL: Record<string, string> = {
  high: 'גבוה',
  medium: 'בינוני',
  low: 'נמוך',
}

const CONFIDENCE_COLOR: Record<string, string> = {
  high: 'bg-green-100 text-green-700',
  medium: 'bg-yellow-100 text-yellow-700',
  low: 'bg-gray-100 text-gray-600',
}

function SpendingTrend({ baskets }: { baskets: Basket[] }) {
  if (baskets.length < 2) return null
  const recent = baskets.slice(0, 3)
  const itemCounts = recent.map((b) => b.items.length)
  const avg = itemCounts.reduce((a, b) => a + b, 0) / itemCounts.length
  const last = itemCounts[0]
  const prev = itemCounts[1] ?? avg

  let arrow = '→'
  let label = 'יציב'
  let color = 'text-gray-500'

  if (last > prev * 1.1) {
    arrow = '↑'
    label = 'עלייה בכמות'
    color = 'text-orange-500'
  } else if (last < prev * 0.9) {
    arrow = '↓'
    label = 'ירידה בכמות'
    color = 'text-blue-500'
  }

  return (
    <div className="bg-white rounded-xl shadow p-4 flex items-center gap-3">
      <span className={`text-3xl font-bold ${color}`}>{arrow}</span>
      <div>
        <p className="font-medium text-gray-800">מגמת קניות</p>
        <p className="text-sm text-gray-500">{label} — {last} פריטים בסל האחרון</p>
      </div>
    </div>
  )
}

function PredictedBasket({
  data,
  onAccept,
  accepting,
}: {
  data: PredictionsResponse
  onAccept: (items: PredictionItem[]) => void
  accepting: boolean
}) {
  if (data.status === 'insufficient_history') {
    const saved = data.baskets_saved ?? 0
    const required = data.baskets_required ?? 3
    return (
      <div className="bg-white rounded-xl shadow p-6 text-center space-y-2">
        <p className="text-xl font-bold text-gray-700">חיזוי הסל הבא</p>
        <p className="text-gray-500 text-sm">
          שמור {required - saved} סלים נוספים כדי לפתוח חיזויים
        </p>
        <div className="mt-3 flex justify-center gap-1">
          {Array.from({ length: required }).map((_, i) => (
            <div
              key={i}
              className={`w-4 h-4 rounded-full ${i < saved ? 'bg-blue-500' : 'bg-gray-200'}`}
            />
          ))}
        </div>
        <p className="text-xs text-gray-400">{saved} / {required}</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl shadow p-4 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-lg font-bold text-gray-800">חיזוי הסל הבא</p>
        <button
          onClick={() => onAccept(data.items)}
          disabled={accepting || data.items.length === 0}
          className="bg-blue-600 text-white text-sm font-semibold px-3 py-1.5 rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {accepting ? 'שומר...' : 'קבל סל'}
        </button>
      </div>
      {data.items.length === 0 ? (
        <p className="text-gray-400 text-sm">אין פריטים לחיזוי כרגע</p>
      ) : (
        <ul className="space-y-2">
          {data.items.map((item) => (
            <li key={item.product_id} className="flex items-center justify-between py-1 border-b border-gray-50 last:border-0">
              <span className="text-sm text-gray-700">{item.product_name || item.product_id}</span>
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-400">×{item.quantity ?? 1}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${CONFIDENCE_COLOR[item.confidence] ?? 'bg-gray-100 text-gray-600'}`}>
                  {CONFIDENCE_LABEL[item.confidence] ?? item.confidence}{item.confidence_pct != null ? ` (${item.confidence_pct}%)` : ''}
                </span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

function PriceTable({ data }: { data: CompareResponse }) {
  const cheapest = data.chains.find((c) => c.cheapest)
  return (
    <div className="bg-white rounded-xl shadow p-4 space-y-3">
      <p className="text-lg font-bold text-gray-800">השוואת מחירים</p>
      {cheapest && (
        <p className="text-sm text-green-700 bg-green-50 px-3 py-1.5 rounded-lg">
          הכי זול: <strong>{cheapest.display_name}</strong> — ₪{cheapest.total.toFixed(2)}
        </p>
      )}
      <div className="grid grid-cols-3 gap-2">
        {data.chains.map((chain) => (
          <div
            key={chain.chain}
            className={`rounded-lg p-3 text-center border-2 ${
              chain.cheapest ? 'border-green-400 bg-green-50' : 'border-gray-100 bg-gray-50'
            }`}
          >
            <p className="text-sm font-bold text-gray-800">{chain.display_name}</p>
            <p className="text-lg font-bold text-blue-700">₪{chain.total.toFixed(2)}</p>
            {chain.cheapest && <p className="text-xs text-green-600 font-medium">הכי זול ✓</p>}
          </div>
        ))}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const basketIdParam = searchParams.get('basket_id')

  const [predictions, setPredictions] = useState<PredictionsResponse | null>(null)
  const [priceData, setPriceData] = useState<CompareResponse | null>(null)
  const [baskets, setBaskets] = useState<Basket[]>([])
  const [selectedBasketId, setSelectedBasketId] = useState<string>(basketIdParam ?? '')
  const [loading, setLoading] = useState(true)
  const [accepting, setAccepting] = useState(false)
  const [priceLoading, setPriceLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([getPredictions(), getBaskets()])
      .then(([pred, baskData]) => {
        setPredictions(pred)
        setBaskets(baskData.baskets)
        if (baskData.baskets.length > 0) {
          const paramValid = basketIdParam && baskData.baskets.some((b) => b._id === basketIdParam)
          setSelectedBasketId(paramValid ? basketIdParam : baskData.baskets[0]._id)
        }
        setLoading(false)
      })
      .catch(() => {
        setError('שגיאה בטעינת הדשבורד')
        setLoading(false)
      })
  }, [])

  useEffect(() => {
    if (!selectedBasketId) return
    setPriceLoading(true)
    comparePrices(selectedBasketId)
      .then((data) => {
        setPriceData(data)
        setPriceLoading(false)
      })
      .catch(() => {
        setPriceData(null)
        setPriceLoading(false)
      })
  }, [selectedBasketId])

  const handleAcceptPrediction = async (items: PredictionItem[]) => {
    setAccepting(true)
    try {
      await createBasket(items.map((i) => ({ product_id: i.product_id, quantity: i.quantity ?? 1 })))
      navigate('/baskets')
    } catch {
      setError('שגיאה בשמירת הסל המחוזה')
    } finally {
      setAccepting(false)
    }
  }

  if (loading) return <p className="text-center text-gray-400 py-16">טוען...</p>

  return (
    <div className="max-w-2xl mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-800">דשבורד</h2>
        <button onClick={() => navigate('/')} className="text-sm text-gray-400 hover:text-gray-600">
          בית
        </button>
      </div>

      {error && <p className="text-red-600 text-sm text-center">{error}</p>}

      {/* Spending trend */}
      <SpendingTrend baskets={baskets} />

      {/* Predicted basket */}
      {predictions && (
        <PredictedBasket
          data={predictions}
          onAccept={handleAcceptPrediction}
          accepting={accepting}
        />
      )}

      {/* Price comparison */}
      {baskets.length > 0 && (
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium text-gray-600">השווה מחירים לסל:</p>
            <select
              value={selectedBasketId}
              onChange={(e) => setSelectedBasketId(e.target.value)}
              className="text-sm border border-gray-200 rounded-lg px-2 py-1 focus:outline-none focus:ring-1 focus:ring-blue-400"
            >
              {baskets.slice(0, 10).map((b, i) => (
                <option key={b._id} value={b._id}>
                  סל {i + 1} — {b.items.length} מוצרים
                </option>
              ))}
            </select>
          </div>
          {priceLoading ? (
            <p className="text-center text-gray-400 text-sm py-4">טוען מחירים...</p>
          ) : priceData ? (
            <PriceTable data={priceData} />
          ) : null}
        </div>
      )}

      {baskets.length === 0 && (
        <div className="text-center py-8">
          <p className="text-gray-400 mb-3">אין סלים עדיין</p>
          <button
            onClick={() => navigate('/basket/new')}
            className="bg-blue-600 text-white text-sm font-semibold px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            צור סל ראשון
          </button>
        </div>
      )}
    </div>
  )
}
