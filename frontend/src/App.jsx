import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import MainLayout from '@/layouts/MainLayout'
import AuthLayout from '@/layouts/AuthLayout'
import LoginPage from '@/pages/LoginPage'
import SignupPage from '@/pages/SignupPage'
import DashboardPage from '@/pages/DashboardPage'
import UploadPage from '@/pages/UploadPage'
import AnalysisPage from '@/pages/AnalysisPage'
import QuestionsPage from '@/pages/QuestionsPage'
import ApprovalPage from '@/pages/ApprovalPage'
import HistoryPage from '@/pages/HistoryPage'
import ExportPage from '@/pages/ExportPage'

function ProtectedRoute({ children }) {
  const token = useAuthStore((s) => s.token)
  return token ? children : <Navigate to="/login" replace />
}

function GuestRoute({ children }) {
  const token = useAuthStore((s) => s.token)
  return !token ? children : <Navigate to="/dashboard" replace />
}

export default function App() {
  return (
    <Routes>
      {/* Guest routes */}
      <Route element={<AuthLayout />}>
        <Route path="/login"  element={<GuestRoute><LoginPage /></GuestRoute>} />
        <Route path="/signup" element={<GuestRoute><SignupPage /></GuestRoute>} />
      </Route>

      {/* Protected routes */}
      <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
        <Route path="/dashboard"              element={<DashboardPage />} />
        <Route path="/upload"                 element={<UploadPage />} />
        <Route path="/analysis/:sessionId"    element={<AnalysisPage />} />
        <Route path="/questions/:sessionId"   element={<QuestionsPage />} />
        <Route path="/approval"              element={<ApprovalPage />} />
        <Route path="/history"               element={<HistoryPage />} />
        <Route path="/export/:sessionId"      element={<ExportPage />} />
      </Route>

      {/* Default */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}
