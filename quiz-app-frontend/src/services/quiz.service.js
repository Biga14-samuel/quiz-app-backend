import api from "./api";

const quizService = {
  async getMyQuizzes(page = 1, perPage = 10) {
    const response = await api.get("/quizzes", {
      params: { page, per_page: perPage },
    });
    return response.data;
  },

  async getQuizById(quizId) {
    const response = await api.get(`/quizzes/${quizId}`);
    return response.data;
  },

  async getQuizByLink(uniqueLink) {
    const response = await api.get(`/quizzes/public/${uniqueLink}`);
    return response.data;
  },

  async createQuiz(quizData) {
    const response = await api.post("/quizzes", quizData);
    return response.data;
  },

  async updateQuiz(quizId, quizData) {
    const response = await api.put(`/quizzes/${quizId}`, quizData);
    return response.data;
  },

  async deleteQuiz(quizId) {
    const response = await api.delete(`/quizzes/${quizId}`);
    return response.data;
  },

  async getQuizStats(quizId) {
    const response = await api.get(`/quizzes/${quizId}/stats`);
    return response.data;
  },
};

export default quizService;
