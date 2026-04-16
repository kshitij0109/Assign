import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { booksService } from '../services/booksService'

export default function BookDetail() {
  const { id } = useParams()
  const [book, setBook] = useState(null)
  const [insights, setInsights] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState('details')

  useEffect(() => {
    const loadData = async () => {
      setLoading(true)
      setError('')

      try {
        const [bookRes, insightsRes, recsRes] = await Promise.all([
          booksService.getBookDetail(id),
          booksService.getBookInsights(id),
          booksService.getBookRecommendations(id),
        ])

        setBook(bookRes.data)
        setInsights(insightsRes.data.results || [])
        setRecommendations(recsRes.data.results || [])
      } catch (err) {
        setError('Failed to load book details. Please try again.')
        console.error(err)
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [id])

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600">Loading book details...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <p className="text-red-600 mb-4">{error}</p>
        <Link to="/dashboard" className="btn btn-primary">
          ← Back to Books
        </Link>
      </div>
    )
  }

  if (!book) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 mb-4">Book not found</p>
        <Link to="/dashboard" className="btn btn-primary">
          ← Back to Books
        </Link>
      </div>
    )
  }

  const getRatingColor = (rating) => {
    if (rating >= 4.5) return 'text-green-600'
    if (rating >= 4) return 'text-blue-600'
    if (rating >= 3.5) return 'text-yellow-600'
    return 'text-gray-600'
  }

  return (
    <div>
      {/* Back Button */}
      <Link to="/dashboard" className="text-blue-600 hover:underline mb-6 inline-block">
        ← Back to Books
      </Link>

      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <div className="h-64 bg-gradient-to-br from-blue-200 to-blue-400 rounded-lg flex items-center justify-center">
              <span className="text-9xl">📕</span>
            </div>
          </div>

          <div className="md:col-span-2">
            <h1 className="text-4xl font-bold text-gray-900 mb-2">{book.title}</h1>
            <p className="text-xl text-gray-600 mb-4">by {book.author}</p>

            <div className="flex items-center space-x-6 mb-6">
              <div className="flex items-center space-x-2">
                <span className="text-3xl">⭐</span>
                <span className={`text-3xl font-bold ${getRatingColor(book.rating)}`}>
                  {book.rating.toFixed(1)}
                </span>
              </div>
              <span className="badge badge-primary">{book.genre}</span>
            </div>

            <div className="prose prose-sm max-w-none mb-6">
              <p className="text-gray-700 leading-relaxed">{book.description}</p>
            </div>

            {book.goodreads_url && (
              <a
                href={book.goodreads_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-outline inline-block"
              >
                🔗 View on Goodreads
              </a>
            )}
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow-md">
        <div className="border-b border-gray-200">
          <div className="flex">
            <button
              onClick={() => setActiveTab('details')}
              className={`px-6 py-4 font-medium transition-colors ${
                activeTab === 'details'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              📖 Details
            </button>
            <button
              onClick={() => setActiveTab('insights')}
              className={`px-6 py-4 font-medium transition-colors ${
                activeTab === 'insights'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              🤖 AI Insights ({insights.length})
            </button>
            <button
              onClick={() => setActiveTab('recommendations')}
              className={`px-6 py-4 font-medium transition-colors ${
                activeTab === 'recommendations'
                  ? 'border-b-2 border-blue-600 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              💡 Recommendations ({recommendations.length})
            </button>
          </div>
        </div>

        <div className="p-8">
          {/* Details Tab */}
          {activeTab === 'details' && (
            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-6">
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">📌 Title</h3>
                  <p className="text-gray-600">{book.title}</p>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">✍️ Author</h3>
                  <p className="text-gray-600">{book.author}</p>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">📂 Genre</h3>
                  <p className="text-gray-600">{book.genre}</p>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">⭐ Rating</h3>
                  <p className="text-gray-600">{book.rating.toFixed(2)} / 5.0</p>
                </div>
              </div>

              <div>
                <h3 className="font-semibold text-gray-900 mb-2">📝 Description</h3>
                <p className="text-gray-600 leading-relaxed">{book.description}</p>
              </div>
            </div>
          )}

          {/* Insights Tab */}
          {activeTab === 'insights' && (
            <div className="space-y-4">
              {insights.length === 0 ? (
                <p className="text-gray-600 text-center py-8">
                  🤔 No AI insights available yet. They will be generated soon.
                </p>
              ) : (
                insights.map((insight) => (
                  <div key={insight.id} className="border border-gray-200 rounded-lg p-6">
                    <div className="flex items-center justify-between mb-3">
                      <h4 className="font-semibold text-gray-900">
                        {insight.insight_type === 'summary' && '📖 Summary'}
                        {insight.insight_type === 'genre' && '📂 Genre'}
                        {insight.insight_type === 'sentiment' && '💭 Sentiment'}
                        {insight.insight_type === 'recommendation' && '💡 Recommendation'}
                      </h4>
                      <span className="text-xs text-gray-500">
                        {new Date(insight.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    <p className="text-gray-600">{insight.content}</p>
                  </div>
                ))
              )}
            </div>
          )}

          {/* Recommendations Tab */}
          {activeTab === 'recommendations' && (
            <div className="space-y-4">
              {recommendations.length === 0 ? (
                <p className="text-gray-600 text-center py-8">
                  🔗 No recommendations available yet.
                </p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {recommendations.map((rec) => (
                    <Link
                      key={rec.id}
                      to={`/books/${rec.recommended_book.id}`}
                      className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
                    >
                      <h4 className="font-semibold text-gray-900 mb-1">
                        {rec.recommended_book.title}
                      </h4>
                      <p className="text-sm text-gray-600 mb-2">
                        by {rec.recommended_book.author}
                      </p>
                      <div className="flex items-center justify-between">
                        <span className="text-xs badge badge-primary">
                          {rec.recommended_book.genre}
                        </span>
                        <span className="text-sm font-medium text-blue-600">
                          {(rec.similarity_score * 100).toFixed(0)}% match
                        </span>
                      </div>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
