import apiClient from './apiClient';

export const queryService = {
  askQuestion: (question, topK = 5) => {
    return apiClient.post('/queries/', {
      question,
      top_k: topK,
    });
  },

  getQueries: (page = 1) => {
    return apiClient.get('/queries/', {
      params: {
        page,
      },
    });
  },

  getQueryDetail: (queryId) => {
    return apiClient.get(`/queries/${queryId}/`);
  },

  deleteQuery: (queryId) => {
    return apiClient.delete(`/queries/${queryId}/`);
  },
};
