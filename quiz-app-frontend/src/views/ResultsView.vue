<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import { CheckCircleIcon, XCircleIcon } from "@heroicons/vue/24/solid";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import { useAttemptStore } from "@/stores/attempt";
import { formatScore } from "@/utils/formatters";

const route = useRoute();
const router = useRouter();
const attemptStore = useAttemptStore();
const toast = useToast();

const loading = ref(true);
const results = ref(null);

const scorePercentage = computed(() => Number(results.value?.score || 0));
const scoreColor = computed(() => {
  const score = scorePercentage.value;
  if (score >= 80) {
    return "#10b981";
  }
  if (score >= 60) {
    return "#f59e0b";
  }
  return "#ef4444";
});
const scoreMessage = computed(() => {
  const score = scorePercentage.value;
  if (score >= 80) {
    return "Excellent travail";
  }
  if (score >= 60) {
    return "Bon travail";
  }
  if (score >= 40) {
    return "Vous pouvez faire mieux";
  }
  return "Continuez a vous entrainer";
});
const correctAnswersCount = computed(() => {
  if (!results.value?.questions) {
    return 0;
  }
  return results.value.questions.filter((question) => question.is_correct).length;
});

async function loadResults() {
  loading.value = true;
  try {
    const data = await attemptStore.fetchResults(route.params.attemptId);
    results.value = data;
  } catch (_error) {
    toast.error("Resultats non trouves");
    router.push({ name: "home" });
  } finally {
    loading.value = false;
  }
}

function goHome() {
  router.push({ name: "home" });
}

onMounted(loadResults);
</script>

<template>
  <div class="results-page">
    <LoadingSpinner v-if="loading" />

    <div v-else-if="results" class="results-content">
      <div class="container">
        <div class="score-card">
          <h1 class="results-title">Resultats du quiz</h1>
          <p class="quiz-title">{{ results.attempt.quiz_title }}</p>

          <div class="score-circle" :style="{ borderColor: scoreColor }">
            <div class="score-value" :style="{ color: scoreColor }">
              {{ formatScore(scorePercentage) }}
            </div>
          </div>

          <p class="score-message">{{ scoreMessage }}</p>

          <div class="score-details">
            <div class="score-detail-item">
              <span class="detail-label">Reponses correctes</span>
              <span class="detail-value">
                {{ correctAnswersCount }} / {{ results.total_questions }}
              </span>
            </div>
          </div>
        </div>

        <div class="answers-section">
          <h2 class="section-title">Detail des reponses</h2>

          <div
            v-for="(question, index) in results.questions"
            :key="question.question.id"
            class="answer-card"
          >
            <div class="answer-header">
              <div class="answer-number">
                <component
                  :is="question.is_correct ? CheckCircleIcon : XCircleIcon"
                  :class="['answer-icon', question.is_correct ? 'icon-correct' : 'icon-incorrect']"
                />
                <span>Question {{ index + 1 }}</span>
              </div>
              <span class="answer-points">
                {{ question.is_correct ? question.question.points : 0 }} / {{ question.question.points }} pts
              </span>
            </div>

            <h3 class="answer-question">{{ question.question.text }}</h3>

            <div class="answer-options">
              <div
                v-for="option in question.question.options"
                :key="option.id"
                :class="[
                  'answer-option',
                  {
                    'option-correct': option.is_correct,
                    'option-selected': question.user_answer?.selected_option_id === option.id,
                    'option-wrong':
                      !option.is_correct && question.user_answer?.selected_option_id === option.id,
                  },
                ]"
              >
                <span class="option-text">{{ option.text }}</span>
                <div class="option-badges">
                  <span v-if="option.is_correct" class="badge badge-correct">Bonne reponse</span>
                  <span
                    v-if="question.user_answer?.selected_option_id === option.id"
                    class="badge badge-selected"
                  >
                    Votre reponse
                  </span>
                </div>
              </div>

              <div v-if="!question.user_answer" class="no-answer">
                Vous n'avez pas repondu a cette question
              </div>
            </div>
          </div>
        </div>

        <div class="results-actions">
          <button type="button" class="btn btn-primary" @click="goHome">Retour a l'accueil</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.results-page {
  min-height: 100%;
  background: var(--bg-secondary);
  padding: 1rem 0;
}

.results-content {
  max-width: 920px;
  margin: 0 auto;
}

.score-card {
  background: linear-gradient(135deg, #0284c7, #14b8a6);
  color: #fff;
  border-radius: var(--radius-md);
  padding: 2rem 1.5rem;
  text-align: center;
  margin-bottom: 1.5rem;
  box-shadow: var(--shadow-lg);
}

.results-title {
  font-size: 1.8rem;
}

.quiz-title {
  margin: 0.5rem 0 1.25rem;
  opacity: 0.92;
}

.score-circle {
  width: 170px;
  height: 170px;
  border: 10px solid;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 1rem;
  background: #fff;
}

.score-value {
  font-size: 2.8rem;
  font-weight: 800;
}

.score-message {
  font-size: 1.15rem;
}

.score-details {
  margin-top: 1.2rem;
  display: flex;
  justify-content: center;
}

.score-detail-item {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.detail-label {
  font-size: 0.8rem;
  text-transform: uppercase;
}

.detail-value {
  font-size: 1.3rem;
  font-weight: 700;
}

.section-title {
  margin-bottom: 1rem;
}

.answer-card {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  padding: 1rem;
  margin-bottom: 1rem;
  box-shadow: var(--shadow-sm);
}

.answer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  gap: 0.75rem;
}

.answer-number {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.answer-icon {
  width: 1.2rem;
  height: 1.2rem;
}

.icon-correct {
  color: #10b981;
}

.icon-incorrect {
  color: #ef4444;
}

.answer-points {
  color: var(--text-secondary);
}

.answer-question {
  margin-bottom: 0.75rem;
}

.answer-options {
  display: grid;
  gap: 0.6rem;
}

.answer-option {
  padding: 0.75rem;
  border: 2px solid var(--border-color);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
}

.option-correct {
  border-color: #10b981;
  background: #ecfdf5;
}

.option-wrong {
  border-color: #ef4444;
  background: #fef2f2;
}

.option-badges {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.badge {
  padding: 0.2rem 0.5rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 600;
}

.badge-correct {
  background: #10b981;
  color: #fff;
}

.badge-selected {
  background: var(--primary-color);
  color: #fff;
}

.no-answer {
  background: #fffbeb;
  color: #92400e;
  padding: 0.75rem;
  border-radius: var(--radius-sm);
}

.results-actions {
  padding: 1rem 0 2rem;
  text-align: center;
}

@media (max-width: 768px) {
  .score-circle {
    width: 140px;
    height: 140px;
    border-width: 8px;
  }

  .score-value {
    font-size: 2.2rem;
  }

  .answer-option {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
