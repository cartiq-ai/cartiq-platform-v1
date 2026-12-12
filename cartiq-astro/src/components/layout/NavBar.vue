<template>
  <nav class="bg-white shadow-sm border-b border-gray-200 fixed top-0 left-0 right-0 z-40">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16">
        <div class="flex">
          <div class="flex-shrink-0 flex items-center">
            <a href="/dashboard" class="flex items-center space-x-2">
              <div class="h-8 w-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <span class="text-white font-bold text-lg">C</span>
              </div>
              <span class="text-xl font-bold text-gray-900">CartIQ</span>
            </a>
          </div>

          <div class="hidden sm:ml-6 sm:flex sm:space-x-8">
            <a href="/dashboard" class="nav-link" :class="{ 'nav-link-active': isActive('/dashboard') }">
              Dashboard
            </a>
            <a href="/search" class="nav-link" :class="{ 'nav-link-active': isActive('/search') }">
              Search
            </a>
            <a href="/tasks" class="nav-link" :class="{ 'nav-link-active': isActive('/tasks') }">
              Tasks
            </a>
          </div>
        </div>

        <div class="flex items-center space-x-4">
          <button @click="showMobileSearch = true" class="sm:hidden p-2 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-100">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </button>

          <template v-if="authStore.isAuthenticated">
            <div class="relative">
              <button @click="showMenu = !showMenu" class="flex items-center space-x-2 p-2 rounded-lg hover:bg-gray-100">
                <div class="h-8 w-8 bg-primary-100 rounded-full flex items-center justify-center">
                  <span class="text-primary-700 font-medium text-sm">{{ userInitials }}</span>
                </div>
              </button>

              <div v-if="showMenu" class="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-50" @click="showMenu = false">
                <a href="/profile" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">Your Profile</a>
                <button @click="handleLogout" class="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-gray-100">Sign out</button>
              </div>
            </div>
          </template>
          <template v-else>
            <a href="/login" class="btn-primary text-sm">Sign in</a>
          </template>

          <button @click="mobileMenuOpen = !mobileMenuOpen" class="sm:hidden p-2 rounded-lg text-gray-500 hover:text-gray-700">
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path v-if="!mobileMenuOpen" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
              <path v-else stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>

      <div v-if="mobileMenuOpen" class="sm:hidden pb-3 space-y-1">
        <a href="/dashboard" class="block py-2 text-base font-medium text-gray-700 hover:text-primary-600">Dashboard</a>
        <a href="/search" class="block py-2 text-base font-medium text-gray-700 hover:text-primary-600">Search</a>
        <a href="/tasks" class="block py-2 text-base font-medium text-gray-700 hover:text-primary-600">Tasks</a>
      </div>
    </div>

    <MobileSearchSheet :show="showMobileSearch" @close="showMobileSearch = false" @search="handleMobileSearch" />
  </nav>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';
import MobileSearchSheet from '@/components/MobileSearchSheet.vue';

const authStore = useAuthStore();
const showMenu = ref(false);
const mobileMenuOpen = ref(false);
const showMobileSearch = ref(false);

const userInitials = computed(() => {
  if (!authStore.user?.name) return 'U';
  return authStore.user.name.split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2);
});

const isActive = (path: string) => {
  if (typeof window === 'undefined') return false;
  return window.location.pathname.startsWith(path);
};

const handleLogout = async () => {
  await authStore.logout();
  window.location.href = '/login';
};

const handleMobileSearch = (query: string) => {
  showMobileSearch.value = false;
  window.location.href = `/search?q=${encodeURIComponent(query)}`;
};

onMounted(() => {
  document.addEventListener('click', () => {
    showMenu.value = false;
  });
});
</script>

<style scoped>
.nav-link {
  @apply inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-500 hover:text-gray-700 border-b-2 border-transparent transition-colors;
}

.nav-link-active {
  @apply text-primary-600 border-primary-600;
}
</style>
