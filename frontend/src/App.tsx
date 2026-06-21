import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from '@/components/Layout'
import ProtectedRoute from '@/components/ProtectedRoute'
import Login from '@/pages/Login'
import Register from '@/pages/Register'
import Dashboard from '@/pages/Dashboard'
import CourseList from '@/pages/CourseList'
import CourseDetail from '@/pages/CourseDetail'
import AssignmentView from '@/pages/AssignmentView'
import ExamView from '@/pages/ExamView'
import GradingQueue from '@/pages/GradingQueue'
import AdminPanel from '@/pages/AdminPanel'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected app routes */}
        <Route element={<ProtectedRoute />}>
          <Route element={<Layout />}>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/courses" element={<CourseList />} />
            <Route path="/courses/:courseId" element={<CourseDetail />} />
            <Route path="/assignments/:assignmentId" element={<AssignmentView />} />
            <Route path="/exams/:examId" element={<ExamView />} />
            {/* Staff routes */}
            <Route path="/grading" element={<GradingQueue />} />
            <Route path="/admin" element={<AdminPanel />} />
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
