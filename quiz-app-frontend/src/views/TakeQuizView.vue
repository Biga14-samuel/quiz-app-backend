<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import { ClockIcon } from "@heroicons/vue/24/outline";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import { useAttemptStore } from "@/stores/attempt";
import { useQuizStore } from "@/stores/quiz";

const route = useRoute();
const router = useRouter();
const quizStore = useQuizStore();
const attemptStore = useAttemptStore();
const toast = useToast();

const quiz = ref(null);
const loading = ref(true);
const submitting = ref(false);
const showNameModal = ref(false);
const participantName = ref("");
const currentQuestionIndex = ref(0);
const timeRemaining = ref(null);
const timer = ref(null);

const currentQuestion = computed(() => quiz.value?.questions?.[currentQuestionIndex.value] || null);
const progress = computed(() => {
  if (!quiz.value?.questions?.length) {
    return 0;
  }
  return ((currentQuestionIndex.value + 1) / quiz.value.questions.length) * 100;
});
const canGoNext = computed(
  () => Boolean(quiz.value?.questions) && currentQuestionIndex.value < quiz.value.questions.length - 1,
);
const canGoPrevious = computed(() => currentQuestionIndex.value > 0);
const isLastQuestion = computed(
  () => Boolean(quiz.value?.questions) && currentQuestionIndex.value === quiz.value.questions.length - 1,
);
const formattedTime = computed(() => {
  if (timeRemaining.value === null) {
    return "";
  }
  const minutes = Math.floor(timeRemaining.value / 60);
  const seconds = timeRemaining.value % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
});

async function loadQuiz() {
  loading.value = true;
  try {
    const quizData = await quizStore.fetchQuizByLink(route.params.uniqueLink);
    quiz.value = quizData;
    showNameModal.value = true;
  } catch (_error) {
    toast.error("Quiz non trouve");
    router.push({ name: "home" });
  } finally {
    loading.value = false;
  }
}

function startTimer() {
  if (timer.value) {
    clearInterval(timer.value);
  }
  timer.value = setInterval(() => {
    timeRemaining.value -= 1;
    if (timeRemaining.value <= 0) {
      clearInterval(timer.value);
      timer.value = null;
      submitQuiz(true);
      toast.warning("Temps ecoule. Le quiz a ete soumis automatiquement.");
    }
  }, 1000);
}

async function startQuiz() {
  if (!participantName.value.trim()) {
    toast.error("Veuillez entrer votre nom");
    return;
  }

  try {
    await attemptStore.startAttempt(route.params.uniqueLink, participantName.value.trim());
    showNameModal.value = false;

    if (quiz.value?.time_limit) {
      timeRemaining.value = Number(quiz.value.time_limit) * 60;
      startTimer();
    }
  } catch (_error) {
    toast.error("Erreur lors du demarrage du quiz");
  }
}

function selectOption(optionId) {
  if (!currentQuestion.value) {
    return;
  }
  attemptStore.recordAnswer(currentQuestion.value.id, optionId);
}

function isOptionSelected(optionId) {
  if (!currentQuestion.value) {
    return false;
  }
  return attemptStore.getAnswerForQuestion(currentQuestion.value.id) === optionId;
}

function goToNext() {
  if (canGoNext.value) {
    currentQuestionIndex.value += 1;
  }
}

function goToPrevious() {
  if (canGoPrevious.value) {
    currentQuestionIndex.value -= 1;
  }
}

async function submitQuiz(force = false) {
  if (!quiz.value) {
    return;
  }

  const unansweredCount = quiz.value.questions.filter(
    (question) => !attemptStore.getAnswerForQuestion(question.id),
  ).length;

  if (!force && unansweredCount > 0) {
    const confirmSubmit = window.confirm(
      `Vous n'avez pas repondu a ${unansweredCount} question(s). Soumettre quand meme ?`,
    );
    if (!confirmSubmit) {
      return;
    }
  }

  submitting.value = true;
  try {
    if (timer.value) {
      clearInterval(timer.value);
      timer.value = null;
    }

    const result = await attemptStore.submitAnswers();
    toast.success("Quiz soumis avec succes");
    router.push({ name: "results", params: { attemptId: result.attempt.id } });
  } catch (_error) {
    toast.error("Erreur lors de la soumission");
  } finally {
    submitting.value = false;
  }
}

onMounted(() => {
  attemptStore.reset();
  loadQuiz();
});

onUnmounted(() => {
  if (timer.value) {
    clearInterval(timer.value);
    timer.value = null;
  }
});
</script>

<template>
  <div class="take-quiz-page">
    <LoadingSpinner v-if="loading" />

    <teleport to="body">
      <div v-if="showNameModal" class="modal-overlay">
        <div class="modal-content">
          <h2>{{ quiz?.title }}</h2>
          <p class="quiz-info">{{ quiz?.description || "Aucune description" }}</p>
          <p class="quiz-meta">
            {{ quiz?.questions?.length }} questions
            <span v-if="quiz?.time_limit"> | {{ quiz.time_limit }} minutes</span>
          </p>

          <div class="form-group">
            <label for="name" class="form-label">Votre nom</label>
            <input
              id="name"
              v-model="participantName"
              type="text"
              class="form-input"
              placeholder="Entrez votre nom"
              autofocus
              @keyup.enter="startQuiz"
            />
          </div>

          <button type="button" class="btn btn-primary btn-block" @click="startQuiz">
            Commencer le quiz
          </button>
        </div>
      </div>
    </teleport>

    <div v-if="!showNameModal && quiz && currentQuestion" class="quiz-interface">
      <div class="quiz-header">
        <div class="container">
          <div class="header-content">
            <div>
              <h1 class="quiz-title">{{ quiz.title }}</h1>
              <p class="quiz-progress">
                Question {{ currentQuestionIndex + 1 }} sur {{ quiz.questions.length }}
              </p>
            </div>
            <div v-if="timeRemaining !== null" class="timer">
              <ClockIcon class="timer-icon" />
              <span class="timer-text">{{ formattedTime }}</span>
            </div>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: `${progress}%` }" />
          </div>
        </div>
      </div>

      <section class="quiz-body">
        <div class="container">
          <div class="question-card">
            <div class="question-header">
              <span class="question-points">{{ currentQuestion.points }} pts</span>
            </div>

            <h2 class="question-text">{{ currentQuestion.text }}</h2>

            <div class="options-list">
              <div
                v-for="option in currentQuestion.options"
                :key="option.id"
                :class="['option-item', { 'option-selected': isOptionSelected(option.id) }]"
                @click="selectOption(option.id)"
              >
                <div class="option-radio">
                  <div v-if="isOptionSelected(option.id)" class="radio-checked" />
                </div>
                <span class="option-text">{{ option.text }}</span>
              </div>
            </div>
          </div>

          <div class="quiz-navigation">
            <button
              type="button"
              class="btn btn-outline"
              :disabled="!canGoPrevious"
              @click="goToPrevious"
            >
              Precedent
            </button>

            <button
              v-if="!isLastQuestion"
              type="button"
              class="btn btn-primary"
              :disabled="!canGoNext"
              @click="goToNext"
            >
              Suivant
            </button>

            <button
              v-else
              type="button"
              class="btn btn-primary"
              :disabled="submitting"
              @click="submitQuiz()"
            >
              {{ submitting ? "Soumission..." : "Terminer" }}
            </button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.take-quiz-page {
  min-height: 100%;
  background: var(--bg-secondary);
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: linear-gradient(135deg, #0284c7, #14b8a6);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  z-index: 1000;
}

.modal-content {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  padding: 2rem;
  max-width: 520px;
  width: 100%;
  box-shadow: var(--shadow-lg);
}

.quiz-info {
  color: var(--text-secondary);
  margin-top: 0.6rem;
}

.quiz-meta {
  margin: 1rem 0 1.5rem;
  color: var(--text-secondary);
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  padding: 0.75rem;
}

.btn-block {
  width: 100%;
}

.quiz-interface {
  min-height: 100%;
  display: flex;
  flex-direction: column;
}

.quiz-header {
  background: var(--bg-primary);
  box-shadow: var(--shadow-sm);
  padding: 1rem 0;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  gap: 1rem;
}

.quiz-title {
  font-size: 1.4rem;
}

.quiz-progress {
  color: var(--text-secondary);
}

.timer {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.45rem 0.9rem;
  border-radius: 999px;
  background: var(--bg-secondary);
}

.timer-icon {
  width: 1rem;
  height: 1rem;
}

.timer-text {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.progress-bar {
  height: 4px;
  width: 100%;
  background: var(--bg-tertiary);
  border-radius: 999px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
  transition: width 0.2s ease;
}

.quiz-body {
  padding: 2rem 0;
}

.question-card {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  padding: 1.5rem;
  box-shadow: var(--shadow-md);
  margin-bottom: 1.25rem;
}

.question-header {
  display: flex;
  justify-content: flex-end;
}

.question-points {
  background: var(--primary-color);
  color: #fff;
  font-size: 0.8rem;
  padding: 0.25rem 0.65rem;
  border-radius: 999px;
}

.question-text {
  margin: 1rem 0 1.25rem;
}

.options-list {
  display: grid;
  gap: 0.75rem;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  padding: 0.95rem;
  border: 2px solid var(--border-color);
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.option-item:hover {
  border-color: var(--primary-color);
}

.option-selected {
  border-color: var(--primary-color);
  background: #eff6ff;
}

.option-radio {
  width: 1.2rem;
  height: 1.2rem;
  border-radius: 50%;
  border: 2px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: center;
}

.option-selected .option-radio {
  border-color: var(--primary-color);
}

.radio-checked {
  width: 0.65rem;
  height: 0.65rem;
  border-radius: 50%;
  background: var(--primary-color);
}

.option-text {
  flex: 1;
}

.quiz-navigation {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: flex-start;
  }

  .quiz-navigation {
    flex-direction: column;
  }
}
</style>
