import { useState, useEffect } from 'react'
import { queryService } from '../services/queryService'
import { Link } from 'react-router-dom'

export default function QueryHistory() {
  const [queries, setQueries] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [selectedQuery, setSelectedQuery] = useState(null)

  const loadQueries = async (page = 1) => {
    setLoading(true)
    setError('')

    try {
      const response = await queryService.getQueries(page)
      setQueries(response.data.results || [])
      const totalCount = response.data.count || 0
      setTotalPages(Math.ceil(totalCount / 10))
    } catch (err) {
      setError('Failed to load query history. Please try again.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadQueries(currentPage)
  }, [currentPage])

  const handleDelete = async (queryId) => {
    if (confirm('Are you sure you want to delete this query?')) {
      try {
        await queryService.deleteQuery(queryId)
        loadQueries(currentPage)
        setSelectedQuery(null)
      } catch (err) {
        setError('Failed to delete query. Please try again.')
        console.error(err)
      }
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">📝 Query History</h1>
        <p className="text-gray-600">
          Review your past questions and answers
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Queries List */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-md">
            <div className="p-4 border-b border-gray-200">
              <h2 className="font-bold text-gray-900">Questions</h2>
            </div>

            {loading ? (
              <div className="p-8 text-center">
                <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              </div>
            ) : queries.length === 0 ? (
              <div className="p-8 text-center">
                <p className="text-gray-600">No queries yet</p>
              </div>
            ) : (
              <div className="max-h-96 overflow-y-auto">
                {queries.map((query) => (
                  <button
                    key={query.id}
                    onClick={() => setSelectedQuery(query)}
                    className={`w-full text-left p-4 border-b border-gray-100 hover:bg-blue-50 transition-colors ${
                      selectedQuery?.id === query.id ? 'bg-blue-50' : ''
                    }`}
                  >
                    <p className="text-sm font-medium text-gray-900 line-clamp-2">
                      {query.question}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(query.created_at).toLocaleDateString()} •{' '}
                      {new Date(query.created_at).toLocaleTimeString([], {
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </p>
                  </button>
                ))}
              </div>
            )}

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="p-4 border-t border-gray-200 flex justify-between items-center text-sm">
                <button
                  onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                  disabled={currentPage === 1}
                  className="text-blue-600 hover:underline disabled:text-gray-400"
                >
                  ← Prev
                </button>
                <span className="text-gray-600">
                  {currentPage} / {totalPages}
                </span>
                <button
                  onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                  disabled={currentPage === totalPages}
                  className="text-blue-600 hover:underline disabled:text-gray-400"
                >
                  Next →
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Query Detail */}
        <div className="lg:col-span-2">
          {selectedQuery ? (
            <div className="bg-white rounded-lg shadow-md p-8">
              {/* Header */}
              <div className="mb-6 pb-6 border-b border-gray-200">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900 mb-2">
                      ❓ {selectedQuery.question}
                    </h2>
                    <p className="text-sm text-gray-500">
                      Asked on {new Date(selectedQuery.created_at).toLocaleString()}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDelete(selectedQuery.id)}
                    className="btn btn-danger text-sm"
                  >
                    🗑️ Delete
                  </button>
                </div>
              </div>

              {/* Answer */}
              <div className="mb-8">
                <h3 className="font-bold text-gray-900 mb-4">📖 Answer</h3>
                <div className="bg-blue-50 rounded-lg p-6 border-l-4 border-blue-500">
                  <p className="text-gray-800 leading-relaxed">
                    {selectedQuery.answer || 'No answer available'}
                  </p>
                </div>
              </div>

              {/* Response Time */}
              {selectedQuery.response_time_ms && (
                <div className="mb-8 p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-600">
                    ⏱️ <strong>Response Time:</strong> {selectedQuery.response_time_ms}ms
                  </p>
                </div>
              )}

              {/* Sources */}
              {selectedQuery.sources && selectedQuery.sources.length > 0 && (
                <div>
                  <h3 className="font-bold text-gray-900 mb-4">📚 Sources</h3>
                  <div className="grid grid-cols-1 gap-3">
                    {Array.isArray(selectedQuery.sources)
                      ? selectedQuery.sources.map((source, index) => (
                        <div
                          key={index}
                          className="p-4 border border-gray-200 rounded-lg bg-white"
                        >
                          <p className="text-gray-900">📖 {source}</p>
                        </div>
                      ))
                      : Object.entries(selectedQuery.sources).map(([key, source], index) => (
                        <div key={index} className="p-4 border border-gray-200 rounded-lg bg-white">
                          <p className="text-gray-900">📖 {source}</p>
                        </div>
                      ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow-md p-12 text-center">
              <p className="text-3xl mb-2">👈</p>
              <p className="text-gray-600">
                Select a question from the list to view details
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
