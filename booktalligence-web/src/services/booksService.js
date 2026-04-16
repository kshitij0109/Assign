import apiClient from './apiClient';

export const booksService = {
  getBooks: (page = 1, search = '', genre = '', ordering = '-rating') => {
    return apiClient.get('/books/', {
      params: {
        page,
        search,
        genre,
        ordering,
      },
    });
  },

  getBookDetail: (bookId) => {
    return apiClient.get(`/books/${bookId}/`);
  },

  getBookInsights: (bookId) => {
    return apiClient.get(`/books/${bookId}/insights/`);
  },

  getBookRecommendations: (bookId) => {
    return apiClient.get(`/books/${bookId}/recommendations/`);
  },

  getRecommendations: () => {
    return apiClient.get('/recommendations/');
  },

  searchBooks: (query) => {
    return apiClient.get('/books/', {
      params: {
        search: query,
      },
    });
  },
};
