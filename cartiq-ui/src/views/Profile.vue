<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-3xl mx-auto py-6 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="px-4 py-6 sm:px-0">
        <div class="border-b border-gray-200 pb-5">
          <h1 class="text-3xl font-bold leading-6 text-gray-900">
            Profile Settings
          </h1>
          <p class="mt-2 max-w-4xl text-sm text-gray-500">
            Manage your account information and preferences
          </p>
        </div>
      </div>

      <div class="px-4 sm:px-0 space-y-6">
        <!-- Profile Information -->
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Profile Information
            </h3>

            <div class="space-y-4">
              <div class="flex items-center space-x-4">
                <div class="h-16 w-16 rounded-full bg-primary-100 flex items-center justify-center">
                  <span class="text-primary-600 font-bold text-xl">
                    {{ userInitials }}
                  </span>
                </div>
                <div>
                  <h4 class="text-lg font-medium text-gray-900">{{ authStore.user?.name }}</h4>
                  <p class="text-sm text-gray-500">{{ authStore.user?.email }}</p>
                  <p class="text-xs text-gray-400">
                    Member since {{ formatDate(authStore.user?.created_at || '') }}
                  </p>
                </div>
              </div>

              <div class="border-t border-gray-200 pt-4">
                <dl class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <dt class="text-sm font-medium text-gray-500">Account Status</dt>
                    <dd class="mt-1">
                      <span :class="[
                        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                        authStore.user?.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      ]">
                        <span :class="[
                          'w-1.5 h-1.5 mr-1.5 rounded-full',
                          authStore.user?.is_active ? 'bg-green-400' : 'bg-red-400'
                        ]"></span>
                        {{ authStore.user?.is_active ? 'Active' : 'Inactive' }}
                      </span>
                    </dd>
                  </div>

                  <div>
                    <dt class="text-sm font-medium text-gray-500">User ID</dt>
                    <dd class="mt-1 text-sm text-gray-900 font-mono">{{ authStore.user?.id }}</dd>
                  </div>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <!-- Account Statistics -->
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Usage Statistics
            </h3>

            <div v-if="isLoadingStats" class="text-center py-8">
              <div class="loading-spinner h-6 w-6 mx-auto"></div>
              <p class="mt-2 text-sm text-gray-500">Loading statistics...</p>
            </div>

            <div v-else class="grid grid-cols-1 gap-5 sm:grid-cols-3">
              <div class="text-center">
                <div class="text-2xl font-bold text-gray-900">{{ stats.totalSearches }}</div>
                <div class="text-sm text-gray-500">Total Searches</div>
              </div>
              <div class="text-center">
                <div class="text-2xl font-bold text-gray-900">{{ stats.completedTasks }}</div>
                <div class="text-sm text-gray-500">Completed Tasks</div>
              </div>
              <div class="text-center">
                <div class="text-2xl font-bold text-gray-900">{{ stats.activeTasks }}</div>
                <div class="text-sm text-gray-500">Active Tasks</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Search Preferences (placeholder for future features) -->
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Search Preferences
            </h3>

            <div class="space-y-4">
              <div class="flex items-center justify-between">
                <div>
                  <dt class="text-sm font-medium text-gray-700">Email Notifications</dt>
                  <dd class="text-sm text-gray-500">Receive email updates about your searches</dd>
                </div>
                <button
                  @click="toggleNotifications"
                  :class="[
                    preferences.emailNotifications ? 'bg-primary-600' : 'bg-gray-200',
                    'relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2'
                  ]"
                >
                  <span
                    :class="[
                      preferences.emailNotifications ? 'translate-x-5' : 'translate-x-0',
                      'pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out'
                    ]"
                  />
                </button>
              </div>

              <div class="flex items-center justify-between">
                <div>
                  <dt class="text-sm font-medium text-gray-700">Real-time Updates</dt>
                  <dd class="text-sm text-gray-500">Get live updates on search progress</dd>
                </div>
                <button
                  @click="toggleRealTimeUpdates"
                  :class="[
                    preferences.realTimeUpdates ? 'bg-primary-600' : 'bg-gray-200',
                    'relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2'
                  ]"
                >
                  <span
                    :class="[
                      preferences.realTimeUpdates ? 'translate-x-5' : 'translate-x-0',
                      'pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out'
                    ]"
                  />
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Account Actions -->
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Account Actions
            </h3>

            <div class="space-y-4">
              <button
                @click="refreshProfile"
                :disabled="isRefreshing"
                class="btn-secondary w-full sm:w-auto flex items-center justify-center disabled:opacity-50"
              >
                <ArrowPathIcon :class="{ 'animate-spin': isRefreshing }" class="h-4 w-4 mr-2" />
                Refresh Profile Data
              </button>

              <div class="border-t border-gray-200 pt-4">
                <button
                  @click="handleLogout"
                  class="btn-secondary text-red-600 hover:text-red-700 hover:bg-red-50 w-full sm:w-auto"
                >
                  <ArrowRightOnRectangleIcon class="h-4 w-4 mr-2" />
                  Sign Out
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { apiService } from '@/services/api'
import {
  ArrowPathIcon,
  ArrowRightOnRectangleIcon
} from '@heroicons/vue/24/outline'

const router = useRouter()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()

const stats = ref({
  totalSearches: 0,
  completedTasks: 0,
  activeTasks: 0
})

const preferences = ref({
  emailNotifications: true,
  realTimeUpdates: true
})

const isLoadingStats = ref(true)
const isRefreshing = ref(false)

const userInitials = computed(() => {
  if (!authStore.user?.name) return ''
  return authStore.user.name
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
})

const formatDate = (dateString: string) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const loadStats = async () => {
  try {
    isLoadingStats.value = true
    const response = await apiService.getUserTasks()
    if (response.success && response.data) {
      const tasks = response.data
      stats.value = {
        totalSearches: tasks.length,
        completedTasks: tasks.filter(t => t.status === 'completed').length,
        activeTasks: tasks.filter(t => !['completed', 'failed'].includes(t.status)).length
      }
    }
  } catch (error) {
    console.error('Failed to load statistics:', error)
  } finally {
    isLoadingStats.value = false
  }
}

const refreshProfile = async () => {
  try {
    isRefreshing.value = true
    await authStore.getCurrentUser()
    await loadStats()
    notificationStore.success('Profile refreshed', 'Your profile data has been updated')
  } catch (error) {
    notificationStore.error('Refresh failed', 'Unable to refresh profile data')
  } finally {
    isRefreshing.value = false
  }
}

const toggleNotifications = () => {
  preferences.value.emailNotifications = !preferences.value.emailNotifications
  notificationStore.info(
    'Preference updated',
    `Email notifications ${preferences.value.emailNotifications ? 'enabled' : 'disabled'}`
  )
}

const toggleRealTimeUpdates = () => {
  preferences.value.realTimeUpdates = !preferences.value.realTimeUpdates
  notificationStore.info(
    'Preference updated',
    `Real-time updates ${preferences.value.realTimeUpdates ? 'enabled' : 'disabled'}`
  )
}

const handleLogout = () => {
  authStore.logout()
  notificationStore.success('Signed out', 'You have been successfully signed out')
  router.push('/login')
}

onMounted(() => {
  loadStats()
})
</script>