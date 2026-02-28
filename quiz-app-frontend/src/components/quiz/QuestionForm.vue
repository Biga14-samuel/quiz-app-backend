<script setup>
import { computed, ref, watch } from "vue";
import {
  PlusIcon,
  TrashIcon,
  ArrowUpIcon,
  ArrowDownIcon,
} from "@heroicons/vue/24/outline";

const props = defineProps({
  question: {
    type: Object,
    required: true,
  },
  index: {
    type: Number,
    required: true,
  },
  canMoveUp: {
    type: Boolean,
    default: false,
  },
  canMoveDown: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["update", "delete", "move-up", "move-down"]);

const localQuestion = ref(JSON.parse(JSON.stringify(props.question)));

watch(
  () => props.question,
  (value) => {
    localQuestion.value = JSON.parse(JSON.stringify(value));
  },
  { deep: true },
);

function updateQuestion() {
  emit("update", JSON.parse(JSON.stringify(localQuestion.value)));
}

function addOption() {
  if (!localQuestion.value.options) {
    localQuestion.value.options = [];
  }
  localQuestion.value.options.push({
    text: "",
    is_correct: false,
    order: localQuestion.value.options.length + 1,
  });
  updateQuestion();
}

function removeOption(optionIndex) {
  localQuestion.value.options.splice(optionIndex, 1);
  updateQuestion();
}

function toggleCorrectAnswer(optionIndex) {
  localQuestion.value.options.forEach((opt, idx) => {
    opt.is_correct = idx === optionIndex;
  });
  updateQuestion();
}

const hasCorrectAnswer = computed(
  () => localQuestion.value.options?.some((opt) => opt.is_correct) || false,
);
</script>

<template>
  <div class="question-form card">
    <div class="question-header">
      <h4>Question {{ index + 1 }}</h4>
      <div class="question-actions">
        <button
          v-if="canMoveUp"
          class="btn-icon"
          title="Monter"
          type="button"
          @click="emit('move-up')"
        >
          <ArrowUpIcon class="icon" />
        </button>
        <button
          v-if="canMoveDown"
          class="btn-icon"
          title="Descendre"
          type="button"
          @click="emit('move-down')"
        >
          <ArrowDownIcon class="icon" />
        </button>
        <button
          class="btn-icon btn-danger"
          title="Supprimer"
          type="button"
          @click="emit('delete')"
        >
          <TrashIcon class="icon" />
        </button>
      </div>
    </div>

    <div class="form-group">
      <label class="form-label">Texte de la question *</label>
      <textarea
        v-model="localQuestion.text"
        class="form-input"
        rows="3"
        placeholder="Quelle est votre question ?"
        required
        @input="updateQuestion"
      />
    </div>

    <div class="form-group">
      <label class="form-label">Points</label>
      <input
        v-model.number="localQuestion.points"
        type="number"
        class="form-input"
        min="1"
        placeholder="1"
        @input="updateQuestion"
      />
    </div>

    <div class="options-section">
      <div class="options-header">
        <label class="form-label">Options de reponse *</label>
        <button class="btn btn-sm btn-outline" type="button" @click="addOption">
          <PlusIcon class="icon" />
          Ajouter une option
        </button>
      </div>

      <div
        v-for="(option, optIndex) in localQuestion.options"
        :key="optIndex"
        class="option-item"
      >
        <input
          :name="`question-${index}`"
          :checked="option.is_correct"
          class="option-radio"
          type="radio"
          @change="toggleCorrectAnswer(optIndex)"
        />
        <input
          v-model="option.text"
          type="text"
          class="form-input option-input"
          :placeholder="`Option ${optIndex + 1}`"
          required
          @input="updateQuestion"
        />
        <button
          class="btn-icon btn-danger"
          type="button"
          :disabled="localQuestion.options.length <= 2"
          @click="removeOption(optIndex)"
        >
          <TrashIcon class="icon" />
        </button>
      </div>

      <p v-if="!hasCorrectAnswer" class="form-error">
        Veuillez selectionner au moins une bonne reponse
      </p>
    </div>
  </div>
</template>

<style scoped>
.question-form {
  margin-bottom: 1.5rem;
}

.question-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 2px solid var(--border-color);
}

.question-header h4 {
  margin: 0;
  color: var(--primary-color);
  font-size: 1.125rem;
}

.question-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-icon {
  background: none;
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  padding: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon:hover:not(:disabled) {
  background-color: var(--bg-tertiary);
}

.btn-icon.btn-danger {
  border-color: var(--danger-color);
  color: var(--danger-color);
}

.btn-icon.btn-danger:hover:not(:disabled) {
  background-color: var(--danger-color);
  color: #fff;
}

.btn-icon:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.icon {
  width: 1.1rem;
  height: 1.1rem;
}

.options-section {
  margin-top: 1.5rem;
}

.options-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.option-item {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  margin-bottom: 0.75rem;
}

.option-radio {
  width: 1.25rem;
  height: 1.25rem;
  cursor: pointer;
  flex-shrink: 0;
}

.option-input {
  flex: 1;
}

textarea.form-input {
  resize: vertical;
  min-height: 80px;
}
</style>
