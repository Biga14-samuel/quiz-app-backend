<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useToast } from "vue-toastification";
import { useAuthStore } from "@/stores/auth";
import LoadingSpinner from "@/components/common/LoadingSpinner.vue";
import AlertMessage from "@/components/common/AlertMessage.vue";

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();
const toast = useToast();

const form = ref({
  email: "",
  password: "",
});
const errors = ref({});
const loading = ref(false);
const errorMessage = ref("");

function validateForm() {
  errors.value = {};

  if (!form.value.email) {
    errors.value.email = "L'email est requis";
  } else if (!/\S+@\S+\.\S+/.test(form.value.email)) {
    errors.value.email = "L'email n'est pas valide";
  }

  if (!form.value.password) {
    errors.value.password = "Le mot de passe est requis";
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
    await authStore.login(form.value);
    toast.success("Connexion reussie");
    const redirect = route.query.redirect || "/dashboard";
    router.push(redirect);
  } catch (error) {
    errorMessage.value = error.response?.data?.message || "Email ou mot de passe incorrect";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-container">
      <div class="auth-card">
        <h1 class="auth-title">Connexion</h1>
        <p class="auth-subtitle">Connectez-vous pour acceder a vos quiz</p>

        <AlertMessage
          v-if="errorMessage"
          type="error"
          :message="errorMessage"
          closable
          @close="errorMessage = ''"
        />

        <form class="auth-form" @submit.prevent="handleSubmit">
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

          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            <LoadingSpinner v-if="loading" size="small" />
            <span v-else>Se connecter</span>
          </button>
        </form>

        <div class="auth-footer">
          <p>Pas encore de compte ?</p>
          <router-link :to="{ name: 'register' }" class="auth-link">Creer un compte</router-link>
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
  background: linear-gradient(140deg, #0ea5e9 0%, #14b8a6 100%);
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
