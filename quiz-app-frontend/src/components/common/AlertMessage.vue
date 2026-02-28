<script setup>
import { computed } from "vue";
import {
  CheckCircleIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  XCircleIcon,
} from "@heroicons/vue/24/outline";

const props = defineProps({
  type: {
    type: String,
    default: "info",
    validator: (value) => ["success", "error", "warning", "info"].includes(value),
  },
  message: {
    type: String,
    required: true,
  },
  closable: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["close"]);

const icon = computed(() => {
  const map = {
    success: CheckCircleIcon,
    error: XCircleIcon,
    warning: ExclamationTriangleIcon,
    info: InformationCircleIcon,
  };
  return map[props.type];
});
</script>

<template>
  <div :class="['alert', `alert-${type}`]">
    <component :is="icon" class="alert-icon" />
    <span class="alert-message">{{ message }}</span>
    <button v-if="closable" class="alert-close" type="button" @click="emit('close')">x</button>
  </div>
</template>

<style scoped>
.alert {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem;
  border-radius: var(--border-radius);
  margin-bottom: var(--spacing-md);
  border: 1px solid;
}

.alert-icon {
  width: 1.3rem;
  height: 1.3rem;
  flex-shrink: 0;
}

.alert-message {
  flex: 1;
}

.alert-close {
  background: none;
  border: none;
  font-size: 1.1rem;
  cursor: pointer;
  padding: 0;
  width: 1.2rem;
  height: 1.2rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  opacity: 0.7;
}

.alert-close:hover {
  opacity: 1;
}

.alert-success {
  background: #d1fae5;
  color: #065f46;
  border-color: #6ee7b7;
}

.alert-error {
  background: #fee2e2;
  color: #991b1b;
  border-color: #fca5a5;
}

.alert-warning {
  background: #fef3c7;
  color: #92400e;
  border-color: #fcd34d;
}

.alert-info {
  background: #dbeafe;
  color: #1e40af;
  border-color: #93c5fd;
}
</style>
