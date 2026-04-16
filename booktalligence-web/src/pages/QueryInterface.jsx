import { useState, useRef, useEffect } from 'react'
import { queryService } from '../services/queryService'

export default function QueryInterface() {
  const [question, setQuestion] = useState('')
  const [topK, setTopK] = useState(5)
  const [loading, setLoading] = useState(false)
  const [response, setResponse] = useState(null)
  const [error, setError] = useState('')
  const [history, setHistory] = useState([])
  const responseRef = useRef(null)

  const loadHistory = async () => {
    try {
      const res = await queryService.getQueries()
      setHistory(res.data.results || [])
    } catch (err) {
      console.error('Failed to load query history:', err)
    }
  }

  useEffect(() => {
    loadHistory()
  }, [])

  const handleAsk = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const res = await queryService.askQuestion(question, topK)
      setResponse(res.data)
      setQuestion('')
      loadHistory()

      // Scroll to response
      setTimeout(() => {
        responseRef.current?.scrollIntoView({ behavior: 'smooth' })
      }, 100)
    } catch (err) {
      setError(
        err.response?.data?.message ||
        err.response?.data?.detail ||
        'Failed to get answer. Please try again.'
      )
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">❓ Ask a Question</h1>
        <p className="text-gray-600">
          Ask anything about our book collection. Our AI will search relevant books and provide intelligent answers.
        </p>
      </div>

      {/* Main Query Section */}
      <div className="bg-white rounded-lg shadow-md p-8 mb-8">
        <form onSubmit={handleAsk} className="space-y-6">
          <div>
            <label htmlFor="question" className="label">
              Your Question
            </label>
            <textarea
              id="question"
              className="input resize-none h-32"
              placeholder="What book would you recommend for learning about artificial intelligence? Or ask anything about books..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              required
              disabled={loading}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label htmlFor="topK" className="label">
                Number of Books to Search
              </label>
              <select
                id="topK"
                className="input"
                value={topK}
                onChange={(e) => setTopK(parseInt(e.target.value))}
                disabled={loading}
              >
                <option value={3}>3 Books</option>
                <option value={5}>5 Books</option>
                <option value={10}>10 Books</option>
              </select>
            </div>

            <div className="flex items-end">
              <button
                type="submit"
                disabled={loading || !question.trim()}
                className="btn btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? '🔄 Thinking...' : '🚀 Ask AI'}
              </button>
            </div>
          </div>
        </form>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {/* Response Section */}
      {response && (
        <div ref={responseRef} className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg shadow-md p-8 mb-8">
          <div className="mb-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-2">📖 Answer</h2>
            <p className="text-gray-600">
              ⏱️ Response time: {response.response_time_ms}ms
            </p>
          </div>

          <div className="bg-white rounded-lg p-6 mb-6 border-l-4 border-blue-500">
            <p className="text-gray-800 leading-relaxed text-lg">
              {response.answer}
            </p>
          </div>

          {response.sources && response.sources.length > 0 && (
            <div>
              <h3 className="font-bold text-gray-900 mb-4">📚 Sources</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {response.sources.map((source, index) => (
                  <div
                    key={index}
                    className="bg-white rounded-lg p-4 border border-gray-200 hover:shadow-md transition-shadow"
                  >
                    <p className="font-medium text-gray-900">📖 {source}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Quick Examples */}
      {!response && (
        <div className="bg-blue-50 rounded-lg p-8 mb-8">
          <h3 className="font-bold text-gray-900 mb-4">💡 Example Questions</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              'What books teach about personal development?',
              'Which books are good for beginners?',
              'Recommend a fiction book for relaxation',
              'What books explore artificial intelligence?',
              'Which books are about philosophy?',
              'What are the highest-rated books in our collection?',
            ].map((example, index) => (
              <button
                key={index}
                onClick={() => {
                  setQuestion(example)
                  setError('')
                  setResponse(null)
                }}
                className="p-4 bg-white rounded-lg text-left hover:shadow-md transition-shadow border border-blue-200 hover:border-blue-400"
              >
                <p className="text-sm text-gray-700">{example}</p>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Recent Queries */}
      {history.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-8">
          <h3 className="font-bold text-gray-900 mb-4">📝 Recent Questions</h3>
          <div className="space-y-3">
            {history.slice(0, 5).map((query) => (
              <button
                key={query.id}
                onClick={() => {
                  setQuestion(query.question)
                  setResponse(null)
                  setError('')
                }}
                className="w-full text-left p-4 rounded-lg hover:bg-blue-50 transition-colors border border-gray-200 group"
              >
                <p className="text-gray-800 group-hover:text-blue-600">❓ {query.question}</p>
                <p className="text-xs text-gray-500 mt-1">
                  {new Date(query.created_at).toLocaleDateString()}
                </p>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
