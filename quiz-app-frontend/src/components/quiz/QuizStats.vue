<script setup>
import { onMounted, ref } from "vue";
import { useQuizStore } from "@/stores/quiz";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import { formatDateTime, formatScore } from "@/utils/formatters";

const props = defineProps({
  quizId: {
    type: Number,
    required: true,
  },
});

const quizStore = useQuizStore();
const stats = ref(null);
const loading = ref(false);
const error = ref(null);

async function loadStats() {
  loading.value = true;
  error.value = null;
  try {
    stats.value = await quizStore.fetchQuizStats(props.quizId);
  } catch (err) {
    error.value = err.message || "Erreur de chargement";
  } finally {
    loading.value = false;
  }
}

onMounted(loadStats);
</script>

<template>
  <div class="quiz-stats">
    <h3>Statistiques du Quiz</h3>

    <LoadingSpinner v-if="loading" />

    <div v-else-if="error" class="error-message">
      {{ error }}
    </div>

    <div v-else-if="stats">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-value">{{ stats.total_attempts }}</div>
          <div class="stat-label">Tentatives</div>
        </div>

        <div class="stat-card">
          <div class="stat-value">{{ formatScore(stats.average_score) }}</div>
          <div class="stat-label">Score Moyen</div>
        </div>

        <div class="stat-card">
          <div class="stat-value">{{ formatScore(stats.highest_score) }}</div>
          <div class="stat-label">Meilleur Score</div>
        </div>

        <div class="stat-card">
          <div class="stat-value">{{ formatScore(stats.lowest_score) }}</div>
          <div class="stat-label">Score Le Plus Bas</div>
        </div>
      </div>

      <div v-if="stats.attempts && stats.attempts.length > 0" class="attempts-list">
        <h4>Dernieres tentatives</h4>
        <table class="attempts-table">
          <thead>
            <tr>
              <th>Participant</th>
              <th>Score</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="attempt in stats.attempts.slice(0, 10)" :key="attempt.id">
              <td>{{ attempt.participant_name }}</td>
              <td>{{ formatScore(attempt.score) }}</td>
              <td>{{ formatDateTime(attempt.completed_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.quiz-stats {
  padding: 1.25rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  color: #fff;
  padding: 1.2rem;
  border-radius: var(--border-radius);
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 0.35rem;
}

.stat-label {
  font-size: 0.82rem;
  opacity: 0.92;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.attempts-list {
  margin-top: 1.5rem;
}

.attempts-list h4 {
  margin-bottom: 0.8rem;
  color: var(--text-primary);
}

.attempts-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--bg-primary);
  border-radius: var(--border-radius);
  overflow: hidden;
}

.attempts-table th {
  background-color: var(--bg-tertiary);
  padding: 0.7rem;
  text-align: left;
  font-weight: 600;
  color: var(--text-primary);
}

.attempts-table td {
  padding: 0.7rem;
  border-top: 1px solid var(--border-color);
  color: var(--text-secondary);
}

.attempts-table tr:hover {
  background-color: var(--bg-secondary);
}

.error-message {
  color: var(--danger-color);
  padding: 1rem;
  background-color: #fee2e2;
  border-radius: var(--border-radius);
  text-align: center;
}
</style>
