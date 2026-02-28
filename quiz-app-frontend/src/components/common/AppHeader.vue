<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import {
  HomeIcon,
  PlusIcon,
  UserIcon,
  ArrowRightOnRectangleIcon,
} from "@heroicons/vue/24/outline";

const router = useRouter();
const authStore = useAuthStore();

const isAuthenticated = computed(() => authStore.isAuthenticated);
const user = computed(() => authStore.user);

async function logout() {
  await authStore.logout();
  router.push({ name: "home" });
}
</script>

<template>
  <header class="app-header">
    <div class="container">
      <nav class="navbar">
        <router-link :to="{ name: 'home' }" class="logo">
          <span class="logo-mark" />
          <span class="logo-text">Quiz App</span>
        </router-link>

        <div class="nav-links">
          <template v-if="isAuthenticated">
            <router-link :to="{ name: 'dashboard' }" class="nav-link">
              <HomeIcon class="icon" />
              Mes Quiz
            </router-link>
            <router-link :to="{ name: 'create-quiz' }" class="nav-link">
              <PlusIcon class="icon" />
              Creer un Quiz
            </router-link>
          </template>
        </div>

        <div class="user-actions">
          <template v-if="isAuthenticated">
            <div class="user-info">
              <UserIcon class="icon" />
              <span>{{ user?.username }}</span>
            </div>
            <button class="btn btn-outline btn-sm" type="button" @click="logout">
              <ArrowRightOnRectangleIcon class="icon" />
              Deconnexion
            </button>
          </template>
          <template v-else>
            <router-link :to="{ name: 'login' }" class="btn btn-outline btn-sm">
              Connexion
            </router-link>
            <router-link :to="{ name: 'register' }" class="btn btn-primary btn-sm">
              Inscription
            </router-link>
          </template>
        </div>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  background: var(--bg-primary);
  box-shadow: var(--shadow-sm);
  position: sticky;
  top: 0;
  z-index: 100;
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 0;
  gap: 2rem;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  text-decoration: none;
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--primary-color);
}

.logo-mark {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  box-shadow: 0 0 0 4px rgba(6, 182, 212, 0.2);
}

.logo-text {
  background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-links {
  display: flex;
  gap: 1rem;
  flex: 1;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  text-decoration: none;
  color: var(--text-secondary);
  border-radius: var(--border-radius);
  transition: all 0.2s ease;
}

.nav-link:hover,
.nav-link.router-link-active {
  background-color: var(--bg-tertiary);
  color: var(--primary-color);
}

.user-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  color: var(--text-secondary);
  font-weight: 500;
}

.icon {
  width: 1.1rem;
  height: 1.1rem;
}

.btn-sm {
  padding: 0.45rem 0.95rem;
  font-size: 0.875rem;
}

@media (max-width: 768px) {
  .navbar {
    flex-wrap: wrap;
  }

  .nav-links {
    order: 3;
    width: 100%;
    margin-top: 0.25rem;
  }
}
</style>
