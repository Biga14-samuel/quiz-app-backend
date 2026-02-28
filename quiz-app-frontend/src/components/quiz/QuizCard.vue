<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import {
  PencilIcon,
  TrashIcon,
  EyeIcon,
  ChartBarIcon,
  ClockIcon,
  QuestionMarkCircleIcon,
  ClipboardDocumentIcon,
} from "@heroicons/vue/24/outline";

const props = defineProps({
  quiz: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(["delete", "view-stats"]);

const router = useRouter();

const statusColor = computed(() => (props.quiz.is_active ? "success" : "warning"));
const statusText = computed(() => (props.quiz.is_active ? "Actif" : "Inactif"));

const shareLink = computed(() => `${window.location.origin}/take/${props.quiz.unique_link}`);

function editQuiz() {
  router.push({ name: "edit-quiz", params: { id: props.quiz.id } });
}

function viewQuiz() {
  router.push({ name: "quiz-detail", params: { id: props.quiz.id } });
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(shareLink.value);
  } catch {
    // Clipboard can fail on insecure origins; ignore silently.
  }
}
</script>

<template>
  <div class="quiz-card">
    <div class="quiz-header">
      <h3 class="quiz-title">{{ quiz.title }}</h3>
      <span :class="['quiz-status', `status-${statusColor}`]">
        {{ statusText }}
      </span>
    </div>

    <p class="quiz-description">{{ quiz.description || "Pas de description" }}</p>

    <div class="quiz-meta">
      <div class="meta-item">
        <QuestionMarkCircleIcon class="meta-icon" />
        <span>{{ quiz.question_count }} questions</span>
      </div>
      <div class="meta-item">
        <ChartBarIcon class="meta-icon" />
        <span>{{ quiz.attempt_count }} tentatives</span>
      </div>
      <div v-if="quiz.time_limit" class="meta-item">
        <ClockIcon class="meta-icon" />
        <span>{{ quiz.time_limit }} min</span>
      </div>
    </div>

    <div class="quiz-actions">
      <button class="btn btn-sm btn-outline" type="button" @click="viewQuiz">
        <EyeIcon class="icon" />
        Voir
      </button>
      <button class="btn btn-sm btn-outline" type="button" @click="editQuiz">
        <PencilIcon class="icon" />
        Modifier
      </button>
      <button class="btn btn-sm btn-primary" type="button" @click="copyLink">
        <ClipboardDocumentIcon class="icon" />
        Copier le lien
      </button>
      <button class="btn btn-sm btn-outline" type="button" @click="emit('view-stats', quiz.id)">
        <ChartBarIcon class="icon" />
        Stats
      </button>
      <button class="btn btn-sm btn-danger" type="button" @click="emit('delete', quiz.id)">
        <TrashIcon class="icon" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.quiz-card {
  background: var(--bg-primary);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  padding: 1.5rem;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.quiz-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.quiz-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 0.75rem;
}

.quiz-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
}

.quiz-status {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.status-success {
  background-color: #d1fae5;
  color: #065f46;
}

.status-warning {
  background-color: #fef3c7;
  color: #92400e;
}

.quiz-description {
  color: var(--text-secondary);
  margin-bottom: 1rem;
  line-height: 1.5;
}

.quiz-meta {
  display: flex;
  gap: 1.25rem;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border-color);
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.meta-icon {
  width: 1rem;
  height: 1rem;
}

.quiz-actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.btn-sm {
  padding: 0.5rem 0.75rem;
  font-size: 0.875rem;
}

.btn-danger {
  background-color: var(--danger-color);
  color: #fff;
}

.btn-danger:hover {
  background-color: #b91c1c;
}

.icon {
  width: 1rem;
  height: 1rem;
}
</style>
