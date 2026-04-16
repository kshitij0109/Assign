import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

export default function Header({ user, onLogout }) {
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)

  const handleLogout = () => {
    onLogout()
    navigate('/login')
  }

  return (
    <header className="bg-white shadow sticky top-0 z-50">
      <div className="container">
        <div className="flex items-center justify-between py-4">
          <div className="flex items-center space-x-3">
            <div className="text-3xl">📖</div>
            <div>
              <h1 className="text-2xl font-bold text-blue-600">BookTalligence</h1>
              <p className="text-xs text-gray-500">AI-Powered Book Intelligence</p>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <div className="hidden sm:flex items-center space-x-2 text-gray-600">
              <span>👤</span>
              <span className="font-medium">{user?.username || 'User'}</span>
            </div>

            <div className="relative">
              <button
                onClick={() => setMenuOpen(!menuOpen)}
                className="text-gray-600 hover:text-gray-900 focus:outline-none"
              >
                ⋮
              </button>

              {menuOpen && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg py-2 z-10">
                  <button
                    onClick={() => {
                      setMenuOpen(false)
                      navigate('/dashboard')
                    }}
                    className="w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100"
                  >
                    📚 Dashboard
                  </button>
                  <button
                    onClick={() => {
                      setMenuOpen(false)
                      navigate('/query')
                    }}
                    className="w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100"
                  >
                    🔍 Ask Question
                  </button>
                  <button
                    onClick={() => {
                      setMenuOpen(false)
                      navigate('/history')
                    }}
                    className="w-full text-left px-4 py-2 text-gray-700 hover:bg-gray-100"
                  >
                    📝 History
                  </button>
                  <div className="border-t my-2"></div>
                  <button
                    onClick={() => {
                      setMenuOpen(false)
                      handleLogout()
                    }}
                    className="w-full text-left px-4 py-2 text-red-600 hover:bg-red-50 font-medium"
                  >
                    🚪 Logout
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}
