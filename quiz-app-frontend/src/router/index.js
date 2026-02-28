import { createRouter, createWebHistory } from "vue-router";

import HomeView from "@/views/HomeView.vue";
import LoginView from "@/views/LoginView.vue";
import RegisterView from "@/views/RegisterView.vue";
import DashboardView from "@/views/DashboardView.vue";
import CreateQuizView from "@/views/CreateQuizView.vue";
import QuizDetailView from "@/views/QuizDetailView.vue";
import TakeQuizView from "@/views/TakeQuizView.vue";
import ResultsView from "@/views/ResultsView.vue";

const routes = [
  {
    path: "/",
    name: "home",
    component: HomeView,
    meta: { requiresAuth: false },
  },
  {
    path: "/login",
    name: "login",
    component: LoginView,
    meta: { requiresAuth: false, hideForAuth: true },
  },
  {
    path: "/register",
    name: "register",
    component: RegisterView,
    meta: { requiresAuth: false, hideForAuth: true },
  },
  {
    path: "/dashboard",
    name: "dashboard",
    component: DashboardView,
    meta: { requiresAuth: true },
  },
  {
    path: "/quiz/create",
    name: "create-quiz",
    component: CreateQuizView,
    meta: { requiresAuth: true },
  },
  {
    path: "/quiz/:id",
    name: "quiz-detail",
    component: QuizDetailView,
    meta: { requiresAuth: true },
    props: true,
  },
  {
    path: "/quiz/:id/edit",
    name: "edit-quiz",
    component: CreateQuizView,
    meta: { requiresAuth: true },
    props: true,
  },
  {
    path: "/take/:uniqueLink",
    name: "take-quiz",
    component: TakeQuizView,
    meta: { requiresAuth: false },
    props: true,
  },
  {
    path: "/results/:attemptId",
    name: "results",
    component: ResultsView,
    meta: { requiresAuth: false },
    props: true,
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("@/views/NotFoundView.vue"),
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) {
      return savedPosition;
    }
    return { top: 0 };
  },
});

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem("access_token");
  const isAuthenticated = Boolean(token);

  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: "login", query: { redirect: to.fullPath } });
    return;
  }

  if (to.meta.hideForAuth && isAuthenticated) {
    next({ name: "dashboard" });
    return;
  }

  next();
});

export default router;
