<script setup>
import { onMounted } from "vue";
import { RouterView } from "vue-router";
import AppHeader from "@/components/common/AppHeader.vue";
import AppFooter from "@/components/common/AppFooter.vue";
import { useAuthStore } from "@/stores/auth";

const authStore = useAuthStore();

onMounted(() => {
  authStore.initializeAuth();
  if (authStore.accessToken && !authStore.user) {
    authStore.fetchCurrentUser().catch(() => {});
  }
});
</script>

<template>
  <div id="app-shell">
    <AppHeader />
    <main class="app-main">
      <RouterView />
    </main>
    <AppFooter />
  </div>
</template>

<style scoped>
#app-shell {
  min-height: 100vh;
  display: grid;
  grid-template-rows: auto 1fr auto;
}

.app-main {
  padding: var(--spacing-lg) 0;
}
</style>
