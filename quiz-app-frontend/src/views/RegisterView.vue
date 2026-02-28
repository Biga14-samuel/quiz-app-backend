<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import { useAuthStore } from "@/stores/auth";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import AlertMessage from "@/components/common/AlertMessage.vue";

const router = useRouter();
const authStore = useAuthStore();
const toast = useToast();

const form = ref({
  username: "",
  email: "",
  password: "",
  confirmPassword: "",
});
const errors = ref({});
const loading = ref(false);
const errorMessage = ref("");

function validateForm() {
  errors.value = {};

  if (!form.value.username || form.value.username.length < 3) {
    errors.value.username = "Le nom d'utilisateur doit contenir au moins 3 caracteres";
  }

  if (!form.value.email) {
    errors.value.email = "L'email est requis";
  } else if (!/\S+@\S+\.\S+/.test(form.value.email)) {
    errors.value.email = "L'email n'est pas valide";
  }

  if (!form.value.password || form.value.password.length < 6) {
    errors.value.password = "Le mot de passe doit contenir au moins 6 caracteres";
  }

  if (form.value.password !== form.value.confirmPassword) {
    errors.value.confirmPassword = "Les mots de passe ne correspondent pas";
  }

  return Object.keys(errors.value).length === 0;
}

async function handleSubmit() {
  errorMessage.value = "";

  if (!validateForm()) {
    return;
  }

  loading.value = true;
  try {
    await authStore.register({
      username: form.value.username,
      email: form.value.email,
      password: form.value.password,
    });
    toast.success("Compte cree avec succes");
    router.push({ name: "dashboard" });
  } catch (error) {
    errorMessage.value = error.response?.data?.message || "Une erreur est survenue";
    if (error.response?.data?.errors) {
      errors.value = error.response.data.errors;
    }
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-container">
      <div class="auth-card">
        <h1 class="auth-title">Inscription</h1>
        <p class="auth-subtitle">Creez votre compte pour commencer</p>

        <AlertMessage
          v-if="errorMessage"
          type="error"
          :message="errorMessage"
          closable
          @close="errorMessage = ''"
        />

        <form class="auth-form" @submit.prevent="handleSubmit">
          <div class="form-group">
            <label for="username" class="form-label">Nom d'utilisateur</label>
            <input
              id="username"
              v-model="form.username"
              type="text"
              class="form-input"
              :class="{ 'input-error': errors.username }"
              placeholder="johndoe"
            />
            <span v-if="errors.username" class="form-error">{{ errors.username }}</span>
          </div>

          <div class="form-group">
            <label for="email" class="form-label">Email</label>
            <input
              id="email"
              v-model="form.email"
              type="email"
              class="form-input"
              :class="{ 'input-error': errors.email }"
              placeholder="votre@email.com"
            />
            <span v-if="errors.email" class="form-error">{{ errors.email }}</span>
          </div>

          <div class="form-group">
            <label for="password" class="form-label">Mot de passe</label>
            <input
              id="password"
              v-model="form.password"
              type="password"
              class="form-input"
              :class="{ 'input-error': errors.password }"
              placeholder="********"
            />
            <span v-if="errors.password" class="form-error">{{ errors.password }}</span>
          </div>

          <div class="form-group">
            <label for="confirmPassword" class="form-label">Confirmer le mot de passe</label>
            <input
              id="confirmPassword"
              v-model="form.confirmPassword"
              type="password"
              class="form-input"
              :class="{ 'input-error': errors.confirmPassword }"
              placeholder="********"
            />
            <span v-if="errors.confirmPassword" class="form-error">{{ errors.confirmPassword }}</span>
          </div>

          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            <LoadingSpinner v-if="loading" size="small" />
            <span v-else>S'inscrire</span>
          </button>
        </form>

        <div class="auth-footer">
          <p>Deja un compte ?</p>
          <router-link :to="{ name: 'login' }" class="auth-link">Se connecter</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page {
  min-height: calc(100vh - 170px);
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(140deg, #0284c7 0%, #0f766e 100%);
  border-radius: var(--border-radius);
  padding: 2rem;
}

.auth-container {
  width: 100%;
  max-width: 450px;
}

.auth-card {
  background: var(--bg-primary);
  border-radius: 12px;
  padding: 2.25rem;
  box-shadow: var(--shadow-lg);
}

.auth-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 0.35rem;
  text-align: center;
}

.auth-subtitle {
  color: var(--text-secondary);
  text-align: center;
  margin-bottom: 1.5rem;
}

.auth-form {
  margin-bottom: 1rem;
}

.btn-block {
  width: 100%;
  justify-content: center;
}

.input-error {
  border-color: var(--danger-color);
}

.auth-footer {
  text-align: center;
  color: var(--text-secondary);
}

.auth-link {
  color: var(--primary-color);
  text-decoration: none;
  font-weight: 600;
  margin-left: 0.4rem;
}

.auth-link:hover {
  text-decoration: underline;
}
</style>
