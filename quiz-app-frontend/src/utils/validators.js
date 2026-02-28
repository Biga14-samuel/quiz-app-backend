export const validateEmail = (email) => {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
};

export const validatePassword = (password) => {
  if (!password || password.length < 6) {
    return { valid: false, message: "Le mot de passe doit contenir au moins 6 caracteres" };
  }
  return { valid: true, message: "" };
};

export const validateUsername = (username) => {
  if (!username || username.length < 3) {
    return { valid: false, message: "Le nom d'utilisateur doit contenir au moins 3 caracteres" };
  }
  return { valid: true, message: "" };
};

export const validateQuizData = (quizData) => {
  const errors = {};

  if (!quizData.title || quizData.title.trim().length < 3) {
    errors.title = "Le titre doit contenir au moins 3 caracteres";
  }

  if (!quizData.questions || quizData.questions.length === 0) {
    errors.questions = "Au moins une question est requise";
  } else {
    quizData.questions.forEach((question, index) => {
      if (!question.text || question.text.trim().length === 0) {
        errors[`question_${index}`] = "Le texte de la question est requis";
      }

      if (!question.options || question.options.length < 2) {
        errors[`question_${index}_options`] = "Au moins 2 options sont requises";
      }

      const hasCorrectAnswer = question.options?.some((opt) => opt.is_correct);
      if (!hasCorrectAnswer) {
        errors[`question_${index}_correct`] = "Au moins une bonne reponse est requise";
      }
    });
  }

  return {
    valid: Object.keys(errors).length === 0,
    errors,
  };
};

// Compatibility helpers kept for existing form code.
export const isValidEmail = (email) => validateEmail(email);
export const minLength = (value, min) => String(value || "").trim().length >= min;
export const validateRegisterForm = ({ username, email, password }) => {
  const errors = {};
  if (!validateUsername(username).valid) {
    errors.username = validateUsername(username).message;
  }
  if (!validateEmail(email)) {
    errors.email = "Email invalide";
  }
  if (!validatePassword(password).valid) {
    errors.password = validatePassword(password).message;
  }
  return errors;
};
