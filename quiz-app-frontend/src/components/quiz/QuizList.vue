<script setup>
import { computed } from "vue";
import QuizCard from "@/components/quiz/QuizCard.vue";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";

const props = defineProps({
  quizzes: {
    type: Array,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  pagination: {
    type: Object,
    default: () => ({}),
  },
});

const emit = defineEmits(["delete", "view-stats", "page-change"]);

const hasQuizzes = computed(() => props.quizzes.length > 0);

function handlePageChange(page) {
  emit("page-change", page);
}
</script>

<template>
  <div class="quiz-list">
    <LoadingSpinner v-if="loading" />

    <div v-else-if="!hasQuizzes" class="empty-state">
      <p class="empty-message">Aucun quiz pour le moment</p>
      <router-link :to="{ name: 'create-quiz' }" class="btn btn-primary">
        Creer mon premier quiz
      </router-link>
    </div>

    <div v-else class="quiz-grid">
      <QuizCard
        v-for="quiz in quizzes"
        :key="quiz.id"
        :quiz="quiz"
        @delete="emit('delete', $event)"
        @view-stats="emit('view-stats', $event)"
      />
    </div>

    <div v-if="pagination.pages > 1" class="pagination">
      <button
        class="btn btn-outline btn-sm"
        type="button"
        :disabled="!pagination.has_prev"
        @click="handlePageChange(pagination.page - 1)"
      >
        Precedent
      </button>

      <span class="pagination-info">Page {{ pagination.page }} sur {{ pagination.pages }}</span>

      <button
        class="btn btn-outline btn-sm"
        type="button"
        :disabled="!pagination.has_next"
        @click="handlePageChange(pagination.page + 1)"
      >
        Suivant
      </button>
    </div>
  </div>
</template>

<style scoped>
.quiz-list {
  width: 100%;
}

.quiz-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
}

.empty-message {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin-bottom: 1.5rem;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.pagination-info {
  color: var(--text-secondary);
  font-size: 0.875rem;
}

@media (max-width: 768px) {
  .quiz-grid {
    grid-template-columns: 1fr;
  }
}
</style>
