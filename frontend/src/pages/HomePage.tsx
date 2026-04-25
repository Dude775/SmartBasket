import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function HomePage() {
  const { user } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="max-w-md mx-auto space-y-6 pt-8">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-800 mb-1">שלום{user?.email ? `, ${user.email}` : ''}!</h2>
        <p className="text-gray-500 text-sm">מה תרצה לעשות היום?</p>
      </div>

      <div className="grid grid-cols-1 gap-3">
        <button
          onClick={() => navigate('/basket/new')}
          className="bg-blue-600 text-white font-semibold py-4 rounded-xl hover:bg-blue-700 text-lg"
        >
          🛒 סל קניות חדש
        </button>
        <button
          onClick={() => navigate('/baskets')}
          className="bg-white border border-gray-200 text-gray-700 font-semibold py-4 rounded-xl hover:bg-gray-50"
        >
          📋 היסטוריית סלים
        </button>
        <button
          onClick={() => navigate('/dashboard')}
          className="bg-white border border-gray-200 text-gray-700 font-semibold py-4 rounded-xl hover:bg-gray-50"
        >
          📊 דשבורד וחיזויים
        </button>
      </div>
    </div>
  )
}
