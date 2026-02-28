import { computed, ref } from "vue";
import { defineStore } from "pinia";
import attemptService from "@/services/attempt.service";

export const useAttemptStore = defineStore("attempt", () => {
  const currentAttempt = ref(null);
  const currentAnswers = ref([]);
  const results = ref(null);
  const loading = ref(false);
  const error = ref(null);

  async function startAttempt(uniqueLink, participantName = "") {
    loading.value = true;
    error.value = null;
    try {
      const response = await attemptService.startAttempt(uniqueLink, participantName);
      currentAttempt.value = response.data;
      currentAnswers.value = [];
      return response.data;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors du demarrage";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  function recordAnswer(questionId, optionId) {
    const existingIndex = currentAnswers.value.findIndex((a) => a.question_id === questionId);
    if (existingIndex !== -1) {
      currentAnswers.value[existingIndex].option_id = optionId;
      return;
    }
    currentAnswers.value.push({
      question_id: questionId,
      option_id: optionId,
    });
  }

  function getAnswerForQuestion(questionId) {
    const answer = currentAnswers.value.find((a) => a.question_id === questionId);
    return answer?.option_id || null;
  }

  async function submitAnswers() {
    if (!currentAttempt.value) {
      throw new Error("Aucune tentative en cours");
    }

    loading.value = true;
    error.value = null;
    try {
      const response = await attemptService.submitAnswers(
        currentAttempt.value.attempt_id,
        currentAnswers.value,
      );
      results.value = response.data;
      return response.data;
    } catch (err) {
      error.value = err.response?.data?.message || "Erreur lors de la soumission";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function fetchResults(attemptId) {
    loading.value = true;
    error.value = null;
    try {
      const response = await attemptService.getAttemptResults(attemptId);
      results.value = response.data;
      return response.data;
    } catch (err) {
      error.value = err.response?.data?.message || "Resultats non trouves";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  function reset() {
    currentAttempt.value = null;
    currentAnswers.value = [];
    results.value = null;
    loading.value = false;
    error.value = null;
  }

  // Compatibility properties/methods for existing views.
  const attemptId = computed(() => currentAttempt.value?.attempt_id ?? null);
  const activeQuiz = computed(() => currentAttempt.value?.quiz ?? null);
  const result = computed(() => results.value);
  const start = (uniqueLink, participantName = "") => startAttempt(uniqueLink, participantName);
  async function submit(answers) {
    currentAnswers.value = Array.isArray(answers) ? answers : [];
    return submitAnswers();
  }

  return {
    currentAttempt,
    currentAnswers,
    results,
    loading,
    error,
    attemptId,
    activeQuiz,
    result,
    startAttempt,
    recordAnswer,
    getAnswerForQuestion,
    submitAnswers,
    fetchResults,
    reset,
    start,
    submit,
  };
});
