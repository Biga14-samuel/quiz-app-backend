import api from "./api";

const attemptService = {
  async startAttempt(uniqueLink, participantName = "") {
    const response = await api.post("/responses/start", {
      unique_link: uniqueLink,
      participant_name: participantName,
    });
    return response.data;
  },

  async submitAnswers(attemptId, answers) {
    const response = await api.post("/responses/submit", {
      attempt_id: attemptId,
      answers,
    });
    return response.data;
  },

  async getAttemptResults(attemptId) {
    const response = await api.get(`/responses/${attemptId}/results`);
    return response.data;
  },
};

export default attemptService;
