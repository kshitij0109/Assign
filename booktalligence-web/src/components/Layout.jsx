import { Outlet, useNavigate, Link } from 'react-router-dom'
import Header from './Header'

export default function Layout({ user, onLogout }) {
  const navigate = useNavigate()

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header user={user} onLogout={handleLogout} />

      <nav className="bg-white shadow">
        <div className="container">
          <div className="flex space-x-8 py-4">
            <Link
              to="/dashboard"
              className="text-gray-600 hover:text-blue-600 font-medium transition"
            >
              📚 Dashboard
            </Link>
            <Link
              to="/query"
              className="text-gray-600 hover:text-blue-600 font-medium transition"
            >
              🔍 Ask Question
            </Link>
            <Link
              to="/history"
              className="text-gray-600 hover:text-blue-600 font-medium transition"
            >
              📝 Query History
            </Link>
          </div>
        </div>
      </nav>

      <main className="container py-8">
        <Outlet />
      </main>

      <footer className="bg-gray-900 text-white py-8 mt-16">
        <div className="container">
          <div className="grid grid-cols-3 gap-8">
            <div>
              <h3 className="font-bold text-lg mb-2">📖 BookTalligence</h3>
              <p className="text-gray-400 text-sm">
                AI-powered book intelligence with RAG capabilities
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Features</h4>
              <ul className="text-gray-400 text-sm space-y-1">
                <li>📚 Book Search & Discovery</li>
                <li>🤖 AI-Powered Recommendations</li>
                <li>❓ RAG Query Interface</li>
                <li>💡 AI Insights</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Built With</h4>
              <p className="text-gray-400 text-sm">
                React • Django • RAG • LLM<br />
                Tailwind CSS • FAISS
              </p>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400 text-sm">
            <p>&copy; 2026 BookTalligence. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
