<script setup>
import { ref, watch } from "vue";
import QuestionForm from "@/components/quiz/QuestionForm.vue";
import { validateQuizData } from "@/utils/validators";

const props = defineProps({
  initialData: {
    type: Object,
    default: null,
  },
  submitLabel: {
    type: String,
    default: "Creer le quiz",
  },
  loading: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["submit"]);

const form = ref({
  title: "",
  description: "",
  time_limit: 20,
  questions: [
    {
      text: "",
      points: 1,
      options: [
        { text: "", is_correct: false, order: 1 },
        { text: "", is_correct: false, order: 2 },
      ],
      order: 1,
    },
  ],
});

const errors = ref({});

watch(
  () => props.initialData,
  (value) => {
    if (!value) {
      return;
    }
    form.value = {
      title: value.title ?? "",
      description: value.description ?? "",
      time_limit: value.time_limit ?? 20,
      questions:
        value.questions?.map((q, qIdx) => ({
          text: q.text ?? "",
          points: q.points ?? 1,
          order: q.order ?? qIdx + 1,
          options:
            q.options?.map((opt, oIdx) => ({
              text: opt.text ?? "",
              is_correct: Boolean(opt.is_correct),
              order: opt.order ?? oIdx + 1,
            })) ?? [],
        })) ?? [],
    };
    if (form.value.questions.length === 0) {
      addQuestion();
    }
  },
  { immediate: true, deep: true },
);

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

function deleteQuestion(index) {
  form.value.questions.splice(index, 1);
  form.value.questions.forEach((q, idx) => {
    q.order = idx + 1;
  });
}

function updateQuestion(index, nextQuestion) {
  form.value.questions[index] = {
    ...nextQuestion,
    order: index + 1,
    options: (nextQuestion.options || []).map((opt, idx) => ({
      ...opt,
      order: idx + 1,
    })),
  };
}

function moveQuestionUp(index) {
  if (index <= 0) return;
  const items = [...form.value.questions];
  [items[index - 1], items[index]] = [items[index], items[index - 1]];
  items.forEach((q, idx) => {
    q.order = idx + 1;
  });
  form.value.questions = items;
}

function moveQuestionDown(index) {
  if (index >= form.value.questions.length - 1) return;
  const items = [...form.value.questions];
  [items[index], items[index + 1]] = [items[index + 1], items[index]];
  items.forEach((q, idx) => {
    q.order = idx + 1;
  });
  form.value.questions = items;
}

function handleSubmit() {
  errors.value = {};
  if (!form.value.title || form.value.title.trim().length < 3) {
    errors.value.title = "Le titre doit contenir au moins 3 caracteres";
    return;
  }

  const result = validateQuizData(form.value);
  errors.value = result.errors;
  if (!result.valid) {
    return;
  }

  if (errors.value.title) {
    return;
  }

  emit("submit", JSON.parse(JSON.stringify(form.value)));
}
</script>

<template>
  <form class="quiz-form" @submit.prevent="handleSubmit">
    <div class="card">
      <h2 class="page-title">{{ submitLabel }}</h2>

      <div class="form-group">
        <label class="form-label">Titre *</label>
        <input v-model="form.title" class="form-input" type="text" required />
        <span v-if="errors.title" class="form-error">{{ errors.title }}</span>
      </div>

      <div class="form-group">
        <label class="form-label">Description</label>
        <textarea v-model="form.description" class="form-textarea" />
      </div>

      <div class="form-group">
        <label class="form-label">Limite de temps (minutes)</label>
        <input v-model.number="form.time_limit" class="form-input" type="number" min="1" />
      </div>

      <span v-if="errors.questions" class="form-error">{{ errors.questions }}</span>
    </div>

    <QuestionForm
      v-for="(question, index) in form.questions"
      :key="`q-${index}`"
      :question="question"
      :index="index"
      :can-move-up="index > 0"
      :can-move-down="index < form.questions.length - 1"
      @update="updateQuestion(index, $event)"
      @delete="deleteQuestion(index)"
      @move-up="moveQuestionUp(index)"
      @move-down="moveQuestionDown(index)"
    />

    <div class="form-actions">
      <button class="btn btn-outline" type="button" @click="addQuestion">
        Ajouter une question
      </button>
      <button class="btn btn-primary" type="submit" :disabled="loading">
        {{ loading ? "En cours..." : submitLabel }}
      </button>
    </div>
  </form>
</template>

<style scoped>
.quiz-form {
  display: grid;
  gap: 1rem;
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}
</style>
