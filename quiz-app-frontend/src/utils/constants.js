export const QUIZ_STATUS = {
  ACTIVE: "active",
  INACTIVE: "inactive",
};

export const QUESTION_TYPES = {
  SINGLE_CHOICE: "single_choice",
  MULTIPLE_CHOICE: "multiple_choice",
};

export const API_ENDPOINTS = {
  AUTH: {
    LOGIN: "/auth/login",
    REGISTER: "/auth/register",
    ME: "/auth/me",
    REFRESH: "/auth/refresh",
  },
  QUIZZES: {
    LIST: "/quizzes",
    DETAIL: (id) => `/quizzes/${id}`,
    PUBLIC: (link) => `/quizzes/public/${link}`,
    STATS: (id) => `/quizzes/${id}/stats`,
  },
  ATTEMPTS: {
    START: "/responses/start",
    SUBMIT: "/responses/submit",
    RESULTS: (id) => `/responses/${id}/results`,
  },
};

export const TOAST_OPTIONS = {
  SUCCESS: {
    type: "success",
    timeout: 3000,
  },
  ERROR: {
    type: "error",
    timeout: 5000,
  },
  WARNING: {
    type: "warning",
    timeout: 4000,
  },
  INFO: {
    type: "info",
    timeout: 3000,
  },
};

export const APP_NAME = import.meta.env.VITE_APP_NAME || "Quiz App";
