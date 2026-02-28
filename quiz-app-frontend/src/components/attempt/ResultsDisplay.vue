<script setup>
import { formatPercent } from "@/utils/formatters";

defineProps({
  result: {
    type: Object,
    required: true,
  },
});
</script>

<template>
  <section class="grid">
    <article class="card">
      <h2 class="page-title">Resultats</h2>
      <p class="score">Score: {{ formatPercent(result.score) }}</p>
      <p>Tentative #{{ result.attempt.id }}</p>
    </article>

    <article class="card" v-for="(item, index) in result.questions" :key="index">
      <h3>{{ item.question.text }}</h3>
      <p>Reponse juste: {{ item.is_correct ? "Oui" : "Non" }}</p>
      <p>Bonne option ID: {{ item.correct_answer_id }}</p>
      <p>Choix utilisateur ID: {{ item.user_answer?.selected_option_id || "-" }}</p>
    </article>
  </section>
</template>

<style scoped>
.score {
  margin: 0.4rem 0;
  font-weight: 700;
  color: var(--brand-700);
}
</style>
