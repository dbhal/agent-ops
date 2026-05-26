import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import NewResearch from './pages/NewResearch'
import RunDetail from './pages/RunDetail'
import RunHistory from './pages/RunHistory'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-7xl mx-auto px-6 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/new" element={<NewResearch />} />
          <Route path="/run/:runId" element={<RunDetail />} />
          <Route path="/history" element={<RunHistory />} />
        </Routes>
      </main>
    </div>
  )
}
