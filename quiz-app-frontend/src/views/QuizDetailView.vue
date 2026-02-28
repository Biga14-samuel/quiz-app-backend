<script setup>
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import { useToast } from "vue-toastification";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import QuizStats from "@/components/quiz/QuizStats.vue";
import { useQuizStore } from "@/stores/quiz";

const route = useRoute();
const toast = useToast();
const quizStore = useQuizStore();
const showStats = ref(false);

async function loadQuiz() {
  try {
    await quizStore.fetchQuizById(Number(route.params.id));
  } catch (err) {
    toast.error(quizStore.error || "Quiz introuvable");
  }
}

function toggleStats() {
  showStats.value = !showStats.value;
}

onMounted(() => {
  loadQuiz();
});
</script>

<template>
  <section class="container detail-page">
    <LoadingSpinner v-if="quizStore.loading" />
    <p v-else-if="quizStore.error" class="form-error">{{ quizStore.error }}</p>

    <template v-else-if="quizStore.currentQuiz">
      <article class="card">
        <div class="quiz-head">
          <h1 class="page-title">{{ quizStore.currentQuiz.title }}</h1>
          <button class="btn btn-outline" type="button" @click="toggleStats">
            {{ showStats ? "Masquer les stats" : "Afficher les stats" }}
          </button>
        </div>
        <p>{{ quizStore.currentQuiz.description || "Pas de description." }}</p>
      </article>

      <article
        v-for="question in quizStore.currentQuiz.questions"
        :key="question.id"
        class="card"
      >
        <h3>{{ question.order }}. {{ question.text }}</h3>
        <ul class="options">
          <li v-for="option in question.options" :key="option.id">
            {{ option.text }} - <strong>{{ option.is_correct ? "Correct" : "Faux" }}</strong>
          </li>
        </ul>
      </article>

      <article v-if="showStats" class="card">
        <QuizStats :quiz-id="Number(route.params.id)" />
      </article>
    </template>
  </section>
</template>

<style scoped>
.detail-page {
  display: grid;
  gap: 1rem;
}

.quiz-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-bottom: 0.75rem;
}

.options {
  margin-top: 0.8rem;
  padding-left: 1rem;
  color: var(--text-secondary);
}
</style>