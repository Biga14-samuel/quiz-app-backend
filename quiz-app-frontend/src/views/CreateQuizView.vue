<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import QuestionForm from "@/components/quiz/QuestionForm.vue";
import { useQuizStore } from "@/stores/quiz";
import { validateQuizData } from "@/utils/validators";

const route = useRoute();
const router = useRouter();
const quizStore = useQuizStore();
const toast = useToast();

const isEditMode = computed(() => Boolean(route.params.id));
const loading = ref(false);
const saving = ref(false);
const lockQuestions = ref(false);

const form = ref({
  title: "",
  description: "",
  time_limit: null,
  is_active: true,
  questions: [],
});

function normalizeTimeLimit(value) {
  if (value === null || value === undefined || value === "") {
    return null;
  }
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    return null;
  }
  return Math.trunc(parsed);
}

async function loadQuiz() {
  loading.value = true;
  try {
    const quiz = await quizStore.fetchQuizById(Number(route.params.id));
    lockQuestions.value = Number(quiz.attempt_count || 0) > 0;
    form.value = {
      title: quiz.title,
      description: quiz.description || "",
      time_limit: quiz.time_limit,
      is_active: quiz.is_active,
      questions: (quiz.questions || []).map((question, qIndex) => ({
        id: question.id,
        text: question.text,
        points: Number(question.points || 1),
        order: qIndex + 1,
        options: (question.options || []).map((option, oIndex) => ({
          id: option.id,
          text: option.text,
          is_correct: Boolean(option.is_correct),
          order: oIndex + 1,
        })),
      })),
    };
  } catch (_error) {
    toast.error("Quiz non trouve");
    router.push({ name: "dashboard" });
  } finally {
    loading.value = false;
  }
}

function addQuestion() {
  form.value.questions.push({
    text: "",
    points: 1,
    order: form.value.questions.length + 1,
    options: [
      { text: "", is_correct: false, order: 1 },
      { text: "", is_correct: false, order: 2 },
    ],
  });
}

function updateQuestion(index, questionData) {
  form.value.questions[index] = {
    ...questionData,
    order: index + 1,
    options: (questionData.options || []).map((option, optionIndex) => ({
      ...option,
      order: optionIndex + 1,
    })),
  };
}

function deleteQuestion(index) {
  form.value.questions.splice(index, 1);
  form.value.questions.forEach((question, questionIndex) => {
    question.order = questionIndex + 1;
  });
}

function moveQuestionUp(index) {
  if (index === 0) {
    return;
  }
  const questions = [...form.value.questions];
  [questions[index - 1], questions[index]] = [questions[index], questions[index - 1]];
  questions.forEach((question, questionIndex) => {
    question.order = questionIndex + 1;
  });
  form.value.questions = questions;
}

function moveQuestionDown(index) {
  if (index === form.value.questions.length - 1) {
    return;
  }
  const questions = [...form.value.questions];
  [questions[index], questions[index + 1]] = [questions[index + 1], questions[index]];
  questions.forEach((question, questionIndex) => {
    question.order = questionIndex + 1;
  });
  form.value.questions = questions;
}

async function handleSubmit() {
  if (!lockQuestions.value) {
    const validation = validateQuizData(form.value);
    if (!validation.valid) {
      toast.error("Veuillez corriger les erreurs du formulaire");
      return;
    }
  } else if (!form.value.title || form.value.title.trim().length < 3) {
    toast.error("Le titre doit contenir au moins 3 caracteres");
    return;
  }

  saving.value = true;
  try {
    const normalizedTimeLimit = normalizeTimeLimit(form.value.time_limit);

    if (isEditMode.value) {
      const payload = {
        title: form.value.title,
        description: form.value.description,
        time_limit: normalizedTimeLimit,
        is_active: form.value.is_active,
      };
      if (!lockQuestions.value) {
        payload.questions = form.value.questions;
      }

      await quizStore.updateQuiz(Number(route.params.id), payload);
      toast.success("Quiz mis a jour avec succes");
    } else {
      const createPayload = {
        ...form.value,
        time_limit: normalizedTimeLimit,
      };
      const newQuiz = await quizStore.createQuiz(createPayload);
      toast.success("Quiz cree avec succes");

      const link = `${window.location.origin}/take/${newQuiz.unique_link}`;
      try {
        await navigator.clipboard.writeText(link);
        toast.info("Lien de partage copie");
      } catch (_error) {
        // Clipboard API may be unavailable on non-secure contexts.
      }
    }

    router.push({ name: "dashboard" });
  } catch (error) {
    toast.error(error.response?.data?.message || "Une erreur est survenue");
  } finally {
    saving.value = false;
  }
}

function cancel() {
  router.push({ name: "dashboard" });
}

onMounted(() => {
  if (isEditMode.value) {
    loadQuiz();
  } else {
    addQuestion();
  }
});
</script>

<template>
  <section class="create-quiz-page">
    <div class="container">
      <div class="page-header">
        <h1 class="page-title">{{ isEditMode ? "Modifier le Quiz" : "Creer un Quiz" }}</h1>
      </div>

      <LoadingSpinner v-if="loading" />

      <form v-else class="quiz-form" @submit.prevent="handleSubmit">
        <div class="card">
          <h2 class="section-title">Informations generales</h2>

          <div class="form-group">
            <label for="title" class="form-label">Titre du quiz *</label>
            <input
              id="title"
              v-model="form.title"
              type="text"
              class="form-input"
              placeholder="Ex: Quiz de mathematiques"
              required
            />
          </div>

          <div class="form-group">
            <label for="description" class="form-label">Description</label>
            <textarea
              id="description"
              v-model="form.description"
              class="form-textarea"
              rows="3"
              placeholder="Decrivez votre quiz"
            />
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="time_limit" class="form-label">Limite de temps (minutes)</label>
              <input
                id="time_limit"
                v-model.number="form.time_limit"
                type="number"
                min="1"
                class="form-input"
                placeholder="Optionnel"
              />
            </div>

            <div class="form-group form-group-checkbox">
              <label class="checkbox-label">
                <input v-model="form.is_active" type="checkbox" class="checkbox-input" />
                <span>Quiz actif</span>
              </label>
            </div>
          </div>
        </div>

        <div class="questions-section">
          <div class="questions-header">
            <h2 class="section-title">Questions</h2>
            <button
              v-if="!lockQuestions"
              type="button"
              class="btn btn-outline"
              @click="addQuestion"
            >
              Ajouter une question
            </button>
          </div>

          <div v-if="lockQuestions" class="card lock-notice">
            Ce quiz a deja des tentatives: seuls les champs generaux sont modifiables.
          </div>

          <div v-if="!lockQuestions && form.questions.length === 0" class="empty-questions">
            <p>Aucune question pour le moment</p>
            <button type="button" class="btn btn-primary" @click="addQuestion">
              Ajouter la premiere question
            </button>
          </div>

          <template v-if="!lockQuestions">
            <QuestionForm
              v-for="(question, index) in form.questions"
              :key="question.id || `question-${index}`"
              :question="question"
              :index="index"
              :can-move-up="index > 0"
              :can-move-down="index < form.questions.length - 1"
              @update="updateQuestion(index, $event)"
              @delete="deleteQuestion(index)"
              @move-up="moveQuestionUp(index)"
              @move-down="moveQuestionDown(index)"
            />
          </template>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-outline" :disabled="saving" @click="cancel">
            Annuler
          </button>
          <button
            type="submit"
            class="btn btn-primary"
            :disabled="saving || (!lockQuestions && form.questions.length === 0)"
          >
            {{ saving ? "Enregistrement..." : isEditMode ? "Mettre a jour" : "Creer le quiz" }}
          </button>
        </div>
      </form>
    </div>
  </section>
</template>

<style scoped>
.create-quiz-page {
  min-height: 100%;
}

.page-header {
  margin-bottom: 1.5rem;
}

.quiz-form {
  max-width: 920px;
  margin: 0 auto;
}

.section-title {
  margin-bottom: 1rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-group-checkbox {
  display: flex;
  align-items: end;
}

.checkbox-label {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.checkbox-input {
  width: 1.1rem;
  height: 1.1rem;
}

.questions-section {
  margin-top: 1.5rem;
}

.questions-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.empty-questions {
  text-align: center;
  padding: 2rem;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border: 2px dashed var(--border-color);
}

.empty-questions p {
  margin-bottom: 0.8rem;
  color: var(--text-secondary);
}

.lock-notice {
  color: var(--warning-color);
  border-color: #fcd34d;
  background: #fffbeb;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 2rem;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .questions-header {
    flex-direction: column;
    align-items: stretch;
    gap: 0.75rem;
  }

  .form-actions {
    flex-direction: column;
  }
}
</style>
