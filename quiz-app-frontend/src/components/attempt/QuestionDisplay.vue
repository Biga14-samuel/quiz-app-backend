<script setup>
const props = defineProps({
  question: {
    type: Object,
    required: true,
  },
  selectedOptionId: {
    type: Number,
    default: null,
  },
});

const emit = defineEmits(["select"]);
</script>

<template>
  <section class="card">
    <h3>{{ question.text }}</h3>
    <p class="points">{{ question.points }} point(s)</p>
    <div class="options">
      <label v-for="option in question.options" :key="option.id" class="option-row">
        <input
          :checked="selectedOptionId === option.id"
          type="radio"
          :name="`q-${question.id}`"
          @change="$emit('select', option.id)"
        />
        <span>{{ option.text }}</span>
      </label>
    </div>
  </section>
</template>

<style scoped>
.points {
  margin: 0.4rem 0 0.8rem;
  color: var(--text-muted);
}

.options {
  display: grid;
  gap: 0.45rem;
}

.option-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  padding: 0.6rem 0.75rem;
}
</style>
