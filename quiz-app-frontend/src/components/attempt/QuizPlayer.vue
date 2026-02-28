<script setup>
import { computed, ref } from "vue";
import QuestionDisplay from "@/components/attempt/QuestionDisplay.vue";

const props = defineProps({
  quiz: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(["submit"]);

const index = ref(0);
const answersMap = ref({});

const currentQuestion = computed(() => props.quiz.questions[index.value]);
const progressText = computed(() => `${index.value + 1} / ${props.quiz.questions.length}`);

function selectOption(optionId) {
  answersMap.value[currentQuestion.value.id] = optionId;
}

function goNext() {
  if (index.value < props.quiz.questions.length - 1) {
    index.value += 1;
  }
}

function goBack() {
  if (index.value > 0) {
    index.value -= 1;
  }
}

function submitQuiz() {
  const answers = Object.entries(answersMap.value).map(([questionId, optionId]) => ({
    question_id: Number(questionId),
    option_id: Number(optionId),
  }));
  emit("submit", answers);
}
</script>

<template>
  <div class="grid">
    <div class="player-head">
      <h2>{{ quiz.title }}</h2>
      <p>{{ progressText }}</p>
    </div>

    <QuestionDisplay
      :question="currentQuestion"
      :selected-option-id="answersMap[currentQuestion.id] || null"
      @select="selectOption"
    />

    <div class="controls">
      <button type="button" class="btn btn-outline" :disabled="index === 0" @click="goBack">Precedent</button>
      <button
        v-if="index < quiz.questions.length - 1"
        type="button"
        class="btn btn-primary"
        @click="goNext"
      >
        Suivant
      </button>
      <button
        v-else
        type="button"
        class="btn btn-secondary"
        @click="submitQuiz"
      >
        Soumettre
      </button>
    </div>
  </div>
</template>

<style scoped>
.player-head {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  align-items: baseline;
}

.controls {
  display: flex;
  justify-content: space-between;
  gap: 0.6rem;
}
</style>
