<template>
  <nav class="bg-white shadow-sm border-b border-gray-200 fixed top-0 left-0 right-0 z-40">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16">
        <div class="flex">
          <!-- Logo -->
          <div class="flex-shrink-0 flex items-center">
            <router-link to="/dashboard" class="flex items-center space-x-2">
              <div class="h-8 w-8 bg-primary-600 rounded-lg flex items-center justify-center">
                <span class="text-white font-bold text-lg">C</span>
              </div>
              <span class="text-xl font-bold text-gray-900">CartIQ</span>
            </router-link>
          </div>

          <!-- Navigation Links -->
          <div class="hidden sm:ml-6 sm:flex sm:space-x-8">
            <router-link
              to="/dashboard"
              class="nav-link"
              :class="{ 'nav-link-active': $route.name === 'dashboard' }"
            >
              Dashboard
            </router-link>
            <router-link
              to="/search"
              class="nav-link"
              :class="{ 'nav-link-active': $route.name === 'search' }"
            >
              Search
            </router-link>
            <router-link
              to="/tasks"
              class="nav-link"
              :class="{ 'nav-link-active': $route.name === 'tasks' }"
            >
              Tasks
            </router-link>
          </div>
        </div>

        <div class="hidden sm:ml-6 sm:flex sm:items-center">
          <!-- Desktop Search Button -->
          <button
            @click="$router.push('/search')"
            class="bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-2 rounded-md text-sm font-medium transition-colors duration-200 flex items-center mr-3"
          >
            <MagnifyingGlassIcon class="h-4 w-4 mr-2" />
            Search
          </button>

          <!-- Profile dropdown -->
          <Menu as="div" class="ml-3 relative">
            <div>
              <MenuButton class="bg-white flex text-sm rounded-full focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500">
                <span class="sr-only">Open user menu</span>
                <div class="h-8 w-8 rounded-full bg-primary-100 flex items-center justify-center">
                  <span class="text-primary-600 font-medium text-sm">
                    {{ userInitials }}
                  </span>
                </div>
              </MenuButton>
            </div>
            <transition
              enter-active-class="transition ease-out duration-200"
              enter-from-class="transform opacity-0 scale-95"
              enter-to-class="transform opacity-100 scale-100"
              leave-active-class="transition ease-in duration-75"
              leave-from-class="transform opacity-100 scale-100"
              leave-to-class="transform opacity-0 scale-95"
            >
              <MenuItems class="origin-top-right absolute right-0 mt-2 w-48 rounded-md shadow-lg py-1 bg-white ring-1 ring-black ring-opacity-5 focus:outline-none">
                <MenuItem v-slot="{ active }">
                  <router-link
                    to="/profile"
                    :class="[active ? 'bg-gray-100' : '', 'block px-4 py-2 text-sm text-gray-700']"
                  >
                    Your Profile
                  </router-link>
                </MenuItem>
                <MenuItem v-slot="{ active }">
                  <button
                    @click="handleLogout"
                    :class="[active ? 'bg-gray-100' : '', 'block w-full text-left px-4 py-2 text-sm text-gray-700']"
                  >
                    Sign out
                  </button>
                </MenuItem>
              </MenuItems>
            </transition>
          </Menu>
        </div>

        <!-- Mobile buttons -->
        <div class="flex items-center space-x-2 sm:hidden">
          <!-- Mobile Search Button -->
          <button
            @click="showMobileSearch = true"
            class="bg-white inline-flex items-center justify-center p-2 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-primary-500"
          >
            <span class="sr-only">Open search</span>
            <MagnifyingGlassIcon class="block h-6 w-6" />
          </button>

          <!-- Mobile menu button -->
          <button
            @click="mobileMenuOpen = !mobileMenuOpen"
            class="bg-white inline-flex items-center justify-center p-2 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-primary-500"
          >
            <span class="sr-only">Open main menu</span>
            <Bars3Icon v-if="!mobileMenuOpen" class="block h-6 w-6" />
            <XMarkIcon v-else class="block h-6 w-6" />
          </button>
        </div>
      </div>
    </div>

    <!-- Mobile menu -->
    <div v-show="mobileMenuOpen" class="sm:hidden">
      <div class="pt-2 pb-3 space-y-1">
        <router-link
          to="/dashboard"
          class="mobile-nav-link"
          :class="{ 'mobile-nav-link-active': $route.name === 'dashboard' }"
          @click="mobileMenuOpen = false"
        >
          Dashboard
        </router-link>
        <router-link
          to="/search"
          class="mobile-nav-link"
          :class="{ 'mobile-nav-link-active': $route.name === 'search' }"
          @click="mobileMenuOpen = false"
        >
          Search
        </router-link>
        <router-link
          to="/tasks"
          class="mobile-nav-link"
          :class="{ 'mobile-nav-link-active': $route.name === 'tasks' }"
          @click="mobileMenuOpen = false"
        >
          Tasks
        </router-link>
      </div>
      <div class="pt-4 pb-3 border-t border-gray-200">
        <div class="flex items-center px-4">
          <div class="flex-shrink-0">
            <div class="h-10 w-10 rounded-full bg-primary-100 flex items-center justify-center">
              <span class="text-primary-600 font-medium">
                {{ userInitials }}
              </span>
            </div>
          </div>
          <div class="ml-3">
            <div class="text-base font-medium text-gray-800">{{ authStore.user?.name }}</div>
            <div class="text-sm font-medium text-gray-500">{{ authStore.user?.email }}</div>
          </div>
        </div>
        <div class="mt-3 space-y-1">
          <router-link
            to="/profile"
            class="mobile-nav-link"
            @click="mobileMenuOpen = false"
          >
            Your Profile
          </router-link>
          <button
            @click="handleLogout"
            class="mobile-nav-link w-full text-left"
          >
            Sign out
          </button>
        </div>
      </div>
    </div>

    <!-- Mobile Search Sheet -->
    <MobileSearchSheet
      :show="showMobileSearch"
      :search-history="searchHistory"
      :is-searching="isSearching"
      @close="showMobileSearch = false"
      @search="handleMobileSearch"
    />
  </nav>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Menu, MenuButton, MenuItem, MenuItems } from '@headlessui/vue'
import { Bars3Icon, XMarkIcon, MagnifyingGlassIcon } from '@heroicons/vue/24/outline'
import { useAuthStore } from '@/stores/auth'
import { apiService } from '@/services/api'
import MobileSearchSheet from '@/components/MobileSearchSheet.vue'

const router = useRouter()
const authStore = useAuthStore()
const mobileMenuOpen = ref(false)
const showMobileSearch = ref(false)
const searchHistory = ref<any[]>([])
const isSearching = ref(false)

const userInitials = computed(() => {
  if (!authStore.user?.name) return ''
  return authStore.user.name
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
})

const loadSearchHistory = async () => {
  try {
    const response = await apiService.getSearchHistory()
    if (response.success && response.data) {
      searchHistory.value = response.data
    }
  } catch (error) {
    console.error('Failed to load search history:', error)
  }
}

const handleMobileSearch = async (query: string) => {
  isSearching.value = true
  try {
    // Navigate to search page with the query
    await router.push({ name: 'search', query: { q: query } })
  } finally {
    isSearching.value = false
  }
}

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
  mobileMenuOpen.value = false
}

onMounted(() => {
  loadSearchHistory()
})
</script>

<style scoped>
.nav-link {
  @apply border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium transition-colors duration-200;
}

.nav-link-active {
  @apply border-primary-500 text-gray-900;
}

.mobile-nav-link {
  @apply text-gray-600 hover:bg-gray-50 hover:border-gray-300 hover:text-gray-800 block pl-3 pr-4 py-2 border-l-4 border-transparent text-base font-medium transition-colors duration-200;
}

.mobile-nav-link-active {
  @apply bg-primary-50 border-primary-500 text-primary-700;
}
</style>