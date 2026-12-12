<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="px-4 py-6 sm:px-0">
        <div class="border-b border-gray-200 pb-5">
          <div class="flex items-center justify-between">
            <div>
              <h1 class="text-3xl font-bold leading-6 text-gray-900">
                Welcome back, {{ authStore.user?.name }}!
              </h1>
              <p class="mt-2 max-w-4xl text-sm text-gray-500">
                Your intelligent shopping assistant dashboard
              </p>
            </div>
            <RealtimeStatus />
          </div>
        </div>
      </div>

      <!-- Quick Actions -->
      <div class="px-4 sm:px-0 mb-8">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <router-link
            to="/search"
            class="relative group bg-white p-6 focus-within:ring-2 focus-within:ring-inset focus-within:ring-primary-500 rounded-lg shadow hover:shadow-md transition-shadow duration-200"
          >
            <div>
              <span class="rounded-lg inline-flex p-3 bg-primary-50 text-primary-600 ring-4 ring-white">
                <MagnifyingGlassIcon class="h-6 w-6" />
              </span>
            </div>
            <div class="mt-8">
              <h3 class="text-lg font-medium">
                <span class="absolute inset-0" aria-hidden="true"></span>
                Start New Search
              </h3>
              <p class="mt-2 text-sm text-gray-500">
                Find products with AI-powered search and price comparisons
              </p>
            </div>
            <span class="pointer-events-none absolute top-6 right-6 text-gray-300 group-hover:text-gray-400" aria-hidden="true">
              <ArrowTopRightOnSquareIcon class="h-6 w-6" />
            </span>
          </router-link>

          <router-link
            to="/tasks"
            class="relative group bg-white p-6 focus-within:ring-2 focus-within:ring-inset focus-within:ring-primary-500 rounded-lg shadow hover:shadow-md transition-shadow duration-200"
          >
            <div>
              <span class="rounded-lg inline-flex p-3 bg-blue-50 text-blue-600 ring-4 ring-white">
                <ClipboardDocumentListIcon class="h-6 w-6" />
              </span>
            </div>
            <div class="mt-8">
              <h3 class="text-lg font-medium">
                <span class="absolute inset-0" aria-hidden="true"></span>
                View Tasks
              </h3>
              <p class="mt-2 text-sm text-gray-500">
                Monitor your search tasks and results
              </p>
            </div>
            <span class="pointer-events-none absolute top-6 right-6 text-gray-300 group-hover:text-gray-400" aria-hidden="true">
              <ArrowTopRightOnSquareIcon class="h-6 w-6" />
            </span>
          </router-link>

          <router-link
            to="/profile"
            class="relative group bg-white p-6 focus-within:ring-2 focus-within:ring-inset focus-within:ring-primary-500 rounded-lg shadow hover:shadow-md transition-shadow duration-200"
          >
            <div>
              <span class="rounded-lg inline-flex p-3 bg-green-50 text-green-600 ring-4 ring-white">
                <UserCircleIcon class="h-6 w-6" />
              </span>
            </div>
            <div class="mt-8">
              <h3 class="text-lg font-medium">
                <span class="absolute inset-0" aria-hidden="true"></span>
                Manage Profile
              </h3>
              <p class="mt-2 text-sm text-gray-500">
                Update your preferences and settings
              </p>
            </div>
            <span class="pointer-events-none absolute top-6 right-6 text-gray-300 group-hover:text-gray-400" aria-hidden="true">
              <ArrowTopRightOnSquareIcon class="h-6 w-6" />
            </span>
          </router-link>
        </div>
      </div>

      <!-- Stats Overview -->
      <div class="px-4 sm:px-0 mb-8">
        <h2 class="text-lg font-medium text-gray-900 mb-4">Overview</h2>
        <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <div class="bg-white overflow-hidden shadow rounded-lg">
            <div class="p-5">
              <div class="flex items-center">
                <div class="flex-shrink-0">
                  <MagnifyingGlassIcon class="h-6 w-6 text-gray-400" />
                </div>
                <div class="ml-5 w-0 flex-1">
                  <dl>
                    <dt class="text-sm font-medium text-gray-500 truncate">Total Searches</dt>
                    <dd class="text-lg font-medium text-gray-900">{{ stats.totalSearches }}</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-white overflow-hidden shadow rounded-lg">
            <div class="p-5">
              <div class="flex items-center">
                <div class="flex-shrink-0">
                  <ClipboardDocumentListIcon class="h-6 w-6 text-gray-400" />
                </div>
                <div class="ml-5 w-0 flex-1">
                  <dl>
                    <dt class="text-sm font-medium text-gray-500 truncate">Active Tasks</dt>
                    <dd class="text-lg font-medium text-gray-900">{{ stats.activeTasks }}</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-white overflow-hidden shadow rounded-lg">
            <div class="p-5">
              <div class="flex items-center">
                <div class="flex-shrink-0">
                  <CheckCircleIcon class="h-6 w-6 text-gray-400" />
                </div>
                <div class="ml-5 w-0 flex-1">
                  <dl>
                    <dt class="text-sm font-medium text-gray-500 truncate">Completed Tasks</dt>
                    <dd class="text-lg font-medium text-gray-900">{{ stats.completedTasks }}</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-white overflow-hidden shadow rounded-lg">
            <div class="p-5">
              <div class="flex items-center">
                <div class="flex-shrink-0">
                  <ClockIcon class="h-6 w-6 text-gray-400" />
                </div>
                <div class="ml-5 w-0 flex-1">
                  <dl>
                    <dt class="text-sm font-medium text-gray-500 truncate">Last Search</dt>
                    <dd class="text-lg font-medium text-gray-900">{{ stats.lastSearchTime }}</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Activity -->
      <div class="px-4 sm:px-0">
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Recent Activity
            </h3>
            <div v-if="isLoadingActivity" class="text-center py-8">
              <div class="loading-spinner h-6 w-6 mx-auto"></div>
              <p class="mt-2 text-sm text-gray-500">Loading recent activity...</p>
            </div>
            <div v-else-if="recentTasks.length === 0" class="text-center py-8">
              <ClipboardDocumentListIcon class="mx-auto h-12 w-12 text-gray-400" />
              <h3 class="mt-2 text-sm font-medium text-gray-900">No recent activity</h3>
              <p class="mt-1 text-sm text-gray-500">Start a new search to see your activity here.</p>
              <div class="mt-6">
                <router-link
                  to="/search"
                  class="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                >
                  <MagnifyingGlassIcon class="-ml-1 mr-2 h-5 w-5" />
                  Start Search
                </router-link>
              </div>
            </div>
            <div v-else class="flow-root">
              <ul role="list" class="-mb-8">
                <li v-for="(task, taskIdx) in recentTasks" :key="task.id">
                  <div class="relative pb-8">
                    <span v-if="taskIdx !== recentTasks.length - 1" class="absolute top-4 left-4 -ml-px h-full w-0.5 bg-gray-200" aria-hidden="true"></span>
                    <div class="relative flex space-x-3">
                      <div>
                        <span :class="[
                          task.status === 'completed' ? 'bg-green-500' :
                          task.status === 'failed' ? 'bg-red-500' : 'bg-blue-500',
                          'h-8 w-8 rounded-full flex items-center justify-center ring-8 ring-white'
                        ]">
                          <CheckCircleIcon v-if="task.status === 'completed'" class="h-5 w-5 text-white" />
                          <ExclamationCircleIcon v-else-if="task.status === 'failed'" class="h-5 w-5 text-white" />
                          <ClockIcon v-else class="h-5 w-5 text-white" />
                        </span>
                      </div>
                      <div class="min-w-0 flex-1 pt-1.5 flex justify-between space-x-4">
                        <div>
                          <p class="text-sm text-gray-500">
                            Task <span class="font-medium text-gray-900">{{ task.id.slice(0, 8) }}</span>
                            <span :class="[
                              task.status === 'completed' ? 'text-green-600' :
                              task.status === 'failed' ? 'text-red-600' : 'text-blue-600'
                            ]">{{ task.status }}</span>
                          </p>
                        </div>
                        <div class="text-right text-sm whitespace-nowrap text-gray-500">
                          {{ formatDate(task.created_at) }}
                        </div>
                      </div>
                    </div>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { apiService, type Task } from '@/services/api'
import RealtimeStatus from '@/components/RealtimeStatus.vue'
import {
  MagnifyingGlassIcon,
  ClipboardDocumentListIcon,
  UserCircleIcon,
  ArrowTopRightOnSquareIcon,
  CheckCircleIcon,
  ExclamationCircleIcon,
  ClockIcon
} from '@heroicons/vue/24/outline'

const authStore = useAuthStore()

const recentTasks = ref<Task[]>([])
const isLoadingActivity = ref(true)

const stats = computed(() => {
  const activeTasks = recentTasks.value.filter(t => !['completed', 'failed'].includes(t.status)).length
  const completedTasks = recentTasks.value.filter(t => t.status === 'completed').length
  const lastTask = recentTasks.value[0]

  return {
    totalSearches: recentTasks.value.length,
    activeTasks,
    completedTasks,
    lastSearchTime: lastTask ? formatDate(lastTask.created_at) : 'Never'
  }
})

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffInSeconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (diffInSeconds < 60) return 'Just now'
  if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)}m ago`
  if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)}h ago`
  return `${Math.floor(diffInSeconds / 86400)}d ago`
}

const loadRecentTasks = async () => {
  try {
    isLoadingActivity.value = true
    const response = await apiService.getUserTasks()
    if (response.success && response.data) {
      recentTasks.value = response.data.slice(0, 10) // Show last 10 tasks
    }
  } catch (error) {
    console.error('Failed to load recent tasks:', error)
  } finally {
    isLoadingActivity.value = false
  }
}

onMounted(() => {
  loadRecentTasks()
})
</script>