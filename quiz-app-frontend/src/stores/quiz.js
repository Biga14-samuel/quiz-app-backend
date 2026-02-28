import { computed, ref } from "vue";
import { defineStore } from "pinia";
import quizService from "@/services/quiz.service";

export const useQuizStore = defineStore("quiz", () => {
  const quizzes = ref([]);
  const currentQuiz = ref(null);
  const loading = ref(false);
  const error = ref(null);
  const pagination = ref({
    page: 1,
    per_page: 10,
    total: 0,
    pages: 0,
    has_next: false,
    has_prev: false,
  });

  const hasQuizzes = computed(() => quizzes.value.length > 0);
  const totalQuizzes = computed(() => pagination.value.total);

  async function fetchQuizzes(page = 1, perPage = 10) {
    loading.value = true;
    error.value = null;
    try {
      const response = await quizService.getMyQuizzes(page, perPage);
      quizzes.value = response.data.quizzes;
      pagination.value = response.data.pagination;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors du chargement des quiz";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function fetchQuizById(quizId) {
    loading.value = true;
    error.value = null;
    try {
      const response = await quizService.getQuizById(quizId);
      currentQuiz.value = response.data.quiz;
      return response.data.quiz;
    } catch (err) {
      error.value = err.response?.data?.message || "Quiz non trouve";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function fetchQuizByLink(uniqueLink) {
    loading.value = true;
    error.value = null;
    try {
      const response = await quizService.getQuizByLink(uniqueLink);
      currentQuiz.value = response.data.quiz;
      return response.data.quiz;
    } catch (err) {
      error.value = err.response?.data?.message || "Quiz non trouve";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function createQuiz(quizData) {
    loading.value = true;
    error.value = null;
    try {
      const response = await quizService.createQuiz(quizData);
      const newQuiz = response.data.quiz;
      quizzes.value.unshift(newQuiz);
      currentQuiz.value = newQuiz;
      return newQuiz;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors de la creation du quiz";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function updateQuiz(quizId, quizData) {
    loading.value = true;
    error.value = null;
    try {
      const response = await quizService.updateQuiz(quizId, quizData);
      const updatedQuiz = response.data.quiz;

      const index = quizzes.value.findIndex((q) => q.id === quizId);
      if (index !== -1) {
        quizzes.value[index] = updatedQuiz;
      }

      if (currentQuiz.value?.id === quizId) {
        currentQuiz.value = updatedQuiz;
      }

      return updatedQuiz;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors de la mise a jour";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function deleteQuiz(quizId) {
    loading.value = true;
    error.value = null;
    try {
      await quizService.deleteQuiz(quizId);
      quizzes.value = quizzes.value.filter((q) => q.id !== quizId);
      if (currentQuiz.value?.id === quizId) {
        currentQuiz.value = null;
      }
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors de la suppression";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function fetchQuizStats(quizId) {
    try {
      const response = await quizService.getQuizStats(quizId);
      return response.data;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors du chargement des stats";
      throw err;
    }
  }

  function reset() {
    quizzes.value = [];
    currentQuiz.value = null;
    loading.value = false;
    error.value = null;
    pagination.value = {
      page: 1,
      per_page: 10,
      total: 0,
      pages: 0,
      has_next: false,
      has_prev: false,
    };
  }

  // Compatibility helpers for existing code paths.
  const fetchMyQuizzes = (params = { page: 1, per_page: 10 }) =>
    fetchQuizzes(params.page ?? 1, params.per_page ?? 10);
  const fetchPublicQuiz = (uniqueLink) => fetchQuizByLink(uniqueLink);

  return {
    quizzes,
    currentQuiz,
    loading,
    error,
    pagination,
    hasQuizzes,
    totalQuizzes,
    fetchQuizzes,
    fetchQuizById,
    fetchQuizByLink,
    createQuiz,
    updateQuiz,
    deleteQuiz,
    fetchQuizStats,
    reset,
    fetchMyQuizzes,
    fetchPublicQuiz,
  };
});
