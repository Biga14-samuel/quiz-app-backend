<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import QuizList from "@/components/quiz/QuizList.vue";
import QuizStats from "@/components/quiz/QuizStats.vue";
import { useAuthStore } from "@/stores/auth";
import { useQuizStore } from "@/stores/quiz";

const router = useRouter();
const authStore = useAuthStore();
const quizStore = useQuizStore();
const toast = useToast();

const selectedQuizForStats = ref(null);
const showStatsModal = ref(false);
const deleteConfirmId = ref(null);

async function loadQuizzes(page = 1) {
  try {
    await quizStore.fetchQuizzes(page);
  } catch (_error) {
    toast.error("Erreur lors du chargement des quiz");
  }
}

function handlePageChange(page) {
  loadQuizzes(page);
}

function handleViewStats(quizId) {
  selectedQuizForStats.value = quizId;
  showStatsModal.value = true;
}

function closeStatsModal() {
  showStatsModal.value = false;
  selectedQuizForStats.value = null;
}

function confirmDelete(quizId) {
  deleteConfirmId.value = quizId;
}

async function handleDelete() {
  if (!deleteConfirmId.value) {
    return;
  }

  try {
    await quizStore.deleteQuiz(deleteConfirmId.value);
    toast.success("Quiz supprime avec succes");
    deleteConfirmId.value = null;
  } catch (_error) {
    toast.error("Erreur lors de la suppression");
  }
}

function cancelDelete() {
  deleteConfirmId.value = null;
}

function createNewQuiz() {
  router.push({ name: "create-quiz" });
}

onMounted(() => {
  loadQuizzes();
});
</script>

<template>
  <div class="dashboard-page">
    <section class="dashboard-content">
      <div class="container">
        <div class="dashboard-header">
          <div>
            <h1 class="page-title">Mes Quiz</h1>
            <p class="page-subtitle">
              Bienvenue, {{ authStore.user?.username }} !
              Vous avez {{ quizStore.totalQuizzes }} quiz.
            </p>
          </div>
          <button type="button" class="btn btn-primary" @click="createNewQuiz">
            Creer un nouveau quiz
          </button>
        </div>

        <QuizList
          :quizzes="quizStore.quizzes"
          :loading="quizStore.loading"
          :pagination="quizStore.pagination"
          @delete="confirmDelete"
          @view-stats="handleViewStats"
          @page-change="handlePageChange"
        />
      </div>
    </section>

    <teleport to="body">
      <div v-if="deleteConfirmId" class="modal-overlay" @click="cancelDelete">
        <div class="modal-content" @click.stop>
          <h3>Confirmer la suppression</h3>
          <p>Etes-vous sur de vouloir supprimer ce quiz ? Cette action est irreversible.</p>
          <div class="modal-actions">
            <button type="button" class="btn btn-outline" @click="cancelDelete">Annuler</button>
            <button type="button" class="btn btn-danger" @click="handleDelete">Supprimer</button>
          </div>
        </div>
      </div>
    </teleport>

    <teleport to="body">
      <div v-if="showStatsModal" class="modal-overlay" @click="closeStatsModal">
        <div class="modal-content modal-large" @click.stop>
          <div class="modal-header">
            <h3>Statistiques du quiz</h3>
            <button type="button" class="btn-close" @click="closeStatsModal">x</button>
          </div>
          <QuizStats v-if="selectedQuizForStats" :quiz-id="selectedQuizForStats" />
        </div>
      </div>
    </teleport>
  </div>
</template>

<style scoped>
.dashboard-page {
  min-height: 100%;
}

.dashboard-content {
  padding: 1.5rem 0;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 2rem;
  gap: 1.5rem;
}

.page-subtitle {
  color: var(--text-secondary);
  font-size: 1rem;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background-color: rgba(15, 23, 42, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-content {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  padding: 1.5rem;
  max-width: 500px;
  width: 100%;
  box-shadow: var(--shadow-lg);
}

.modal-content h3 {
  margin-bottom: 0.75rem;
}

.modal-content p {
  color: var(--text-secondary);
  margin-bottom: 1.2rem;
}

.modal-large {
  max-width: 860px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}

.btn-danger {
  background: var(--danger-color);
  border-color: var(--danger-color);
  color: #fff;
}

.btn-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .dashboard-header {
    flex-direction: column;
  }
}
</style>
