import { Link } from 'react-router-dom'

export default function BookCard({ book }) {
  const getRatingColor = (rating) => {
    if (rating >= 4.5) return 'bg-green-100 text-green-800'
    if (rating >= 4) return 'bg-blue-100 text-blue-800'
    if (rating >= 3.5) return 'bg-yellow-100 text-yellow-800'
    return 'bg-gray-100 text-gray-800'
  }

  return (
    <Link to={`/books/${book.id}`}>
      <div className="card cursor-pointer">
        <div className="mb-4">
          <div className="h-32 bg-gradient-to-br from-blue-200 to-blue-400 rounded-lg flex items-center justify-center">
            <span className="text-5xl">📕</span>
          </div>
        </div>

        <h3 className="font-bold text-lg mb-1 line-clamp-2">{book.title}</h3>
        <p className="text-gray-600 text-sm mb-3">by {book.author}</p>

        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <span className="text-yellow-400">⭐</span>
            <span className={`text-sm px-2 py-1 rounded ${getRatingColor(book.rating)}`}>
              {book.rating.toFixed(1)}
            </span>
          </div>
          <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
            {book.genre}
          </span>
        </div>

        <p className="text-gray-600 text-sm mt-3 line-clamp-2">
          {book.description}
        </p>
      </div>
    </Link>
  )
}
