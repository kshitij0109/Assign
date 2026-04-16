import { useState, useEffect } from 'react'
import { booksService } from '../services/booksService'
import BookCard from '../components/BookCard'

export default function Dashboard() {
  const [books, setBooks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [search, setSearch] = useState('')
  const [genre, setGenre] = useState('')
  const [ordering, setOrdering] = useState('-rating')

  const genres = ['Fiction', 'Non-Fiction', 'Science', 'Philosophy', 'History']

  const loadBooks = async () => {
    setLoading(true)
    setError('')

    try {
      const response = await booksService.getBooks(currentPage, search, genre, ordering)
      setBooks(response.data.results || [])
      const totalCount = response.data.count || 0
      setTotalPages(Math.ceil(totalCount / 10))
    } catch (err) {
      setError('Failed to load books. Please try again.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    setCurrentPage(1)
  }, [search, genre, ordering])

  useEffect(() => {
    loadBooks()
  }, [currentPage, search, genre, ordering])

  const handleSearch = (e) => {
    e.preventDefault()
    setCurrentPage(1)
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">📚 Book Collection</h1>
        <p className="text-gray-600">Discover amazing books with AI-powered recommendations</p>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="label">Search Books</label>
            <input
              type="text"
              className="input"
              placeholder="Search by title or author..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div>
            <label className="label">Genre</label>
            <select
              className="input"
              value={genre}
              onChange={(e) => setGenre(e.target.value)}
            >
              <option value="">All Genres</option>
              {genres.map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">Sort By</label>
            <select
              className="input"
              value={ordering}
              onChange={(e) => setOrdering(e.target.value)}
            >
              <option value="-rating">Highest Rated</option>
              <option value="rating">Lowest Rated</option>
              <option value="title">Title A-Z</option>
              <option value="-title">Title Z-A</option>
              <option value="-created_at">Newest</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={handleSearch}
              className="btn btn-primary w-full"
            >
              🔍 Search
            </button>
          </div>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {/* Loading State */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading books...</p>
          </div>
        </div>
      ) : books.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-2xl">🤔</p>
          <p className="text-gray-600 mt-2">No books found. Try adjusting your filters.</p>
        </div>
      ) : (
        <>
          {/* Books Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            {books.map((book) => (
              <BookCard key={book.id} book={book} />
            ))}
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex justify-center items-center space-x-4 py-8">
              <button
                onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
                disabled={currentPage === 1}
                className="btn btn-secondary disabled:opacity-50"
              >
                ← Previous
              </button>

              <span className="text-gray-600">
                Page {currentPage} of {totalPages}
              </span>

              <button
                onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
                disabled={currentPage === totalPages}
                className="btn btn-secondary disabled:opacity-50"
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
