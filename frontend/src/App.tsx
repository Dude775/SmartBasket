import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import BasketBuilderPage from './pages/BasketBuilderPage'
import BasketHistoryPage from './pages/BasketHistoryPage'
import BasketDetailPage from './pages/BasketDetailPage'
import DashboardPage from './pages/DashboardPage'

function AppRoutes() {
  return (
    <Layout>
      <Routes>
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <HomePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/basket/new"
          element={
            <ProtectedRoute>
              <BasketBuilderPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/baskets"
          element={
            <ProtectedRoute>
              <BasketHistoryPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/baskets/:id"
          element={
            <ProtectedRoute>
              <BasketDetailPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          }
        />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
