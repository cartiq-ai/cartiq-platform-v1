<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="px-4 py-6 sm:px-0">
        <div class="border-b border-gray-200 pb-5 flex justify-between items-center">
          <div>
            <div class="flex items-center space-x-3">
              <h1 class="text-3xl font-bold leading-6 text-gray-900">
                Tasks
              </h1>
              <RealtimeStatus />
            </div>
            <p class="mt-2 max-w-4xl text-sm text-gray-500">
              Monitor your search tasks and view results
            </p>
          </div>
          <button
            @click="refreshTasks"
            :disabled="isLoading"
            class="btn-secondary flex items-center disabled:opacity-50"
          >
            <ArrowPathIcon :class="{ 'animate-spin': isLoading }" class="h-4 w-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>

      <!-- Task Status Filter -->
      <div class="px-4 sm:px-0 mb-6">
        <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
          <div class="flex items-center space-x-4">
            <span class="text-sm font-medium text-gray-700">Filter by status:</span>
            <div class="flex space-x-2">
              <button
                v-for="status in statusFilters"
                :key="status.value"
                @click="selectedStatus = status.value"
                :class="[
                  'px-3 py-1 text-xs font-medium rounded-full transition-colors duration-200',
                  selectedStatus === status.value
                    ? status.activeClass
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                ]"
              >
                {{ status.label }}
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Tasks List -->
      <div class="px-4 sm:px-0">
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <!-- Loading State -->
            <div v-if="isLoading" class="text-center py-8">
              <div class="loading-spinner h-8 w-8 mx-auto mb-4"></div>
              <p class="text-gray-600">Loading tasks...</p>
            </div>

            <!-- Empty State -->
            <div v-else-if="filteredTasks.length === 0" class="text-center py-8">
              <ClipboardDocumentListIcon class="mx-auto h-12 w-12 text-gray-400" />
              <h3 class="mt-2 text-sm font-medium text-gray-900">No tasks found</h3>
              <p class="mt-1 text-sm text-gray-500">
                {{ selectedStatus === 'all' ? 'Start a search to create your first task.' : `No ${selectedStatus} tasks found.` }}
              </p>
              <div v-if="selectedStatus === 'all'" class="mt-6">
                <router-link
                  to="/search"
                  class="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
                >
                  <MagnifyingGlassIcon class="-ml-1 mr-2 h-5 w-5" />
                  Start Search
                </router-link>
              </div>
            </div>

            <!-- Mobile Tasks List -->
            <div v-else-if="isMobile" class="space-y-3">
              <MobileTaskCard
                v-for="task in filteredTasks"
                :key="task.id"
                :task="task"
                :is-refreshing="refreshingTasks.has(task.id)"
                @refresh="refreshTask"
                @view-details="viewTaskDetails"
              />
            </div>

            <!-- Desktop Tasks List -->
            <div v-else class="space-y-4">
              <div
                v-for="task in filteredTasks"
                :key="task.id"
                class="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-colors duration-200"
              >
                <div class="flex items-start justify-between">
                  <div class="flex-1">
                    <div class="flex items-center space-x-3 mb-2">
                      <span class="font-mono text-sm text-gray-600">{{ task.id.slice(0, 8) }}</span>
                      <span :class="[
                        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                        getStatusStyle(task.status)
                      ]">
                        <span :class="[
                          'w-1.5 h-1.5 mr-1.5 rounded-full',
                          getStatusDotStyle(task.status)
                        ]"></span>
                        {{ task.status }}
                      </span>
                    </div>

                    <div class="space-y-2">
                      <div class="text-sm text-gray-500">
                        <span class="font-medium">Created:</span> {{ formatDate(task.created_at) }}
                      </div>
                      <div v-if="task.updated_at !== task.created_at" class="text-sm text-gray-500">
                        <span class="font-medium">Updated:</span> {{ formatDate(task.updated_at) }}
                      </div>
                      <div v-if="task.error" class="text-sm text-red-600">
                        <span class="font-medium">Error:</span> {{ task.error }}
                      </div>
                      <div v-if="task.result && task.status === 'completed'" class="text-sm text-green-600">
                        <span class="font-medium">Completed successfully</span>
                      </div>
                    </div>
                  </div>

                  <div class="flex items-center space-x-2">
                    <button
                      @click="viewTaskDetails(task)"
                      class="text-sm text-primary-600 hover:text-primary-500 font-medium"
                    >
                      View Details
                    </button>
                    <button
                      v-if="['pending', 'running'].includes(task.status)"
                      @click="refreshTask(task.id)"
                      :disabled="refreshingTasks.has(task.id)"
                      class="text-sm text-gray-600 hover:text-gray-500 font-medium disabled:opacity-50"
                    >
                      <ArrowPathIcon :class="{ 'animate-spin': refreshingTasks.has(task.id) }" class="h-4 w-4" />
                    </button>
                  </div>
                </div>

                <!-- Task Progress Bar -->
                <div v-if="['pending', 'running'].includes(task.status)" class="mt-3">
                  <div class="w-full bg-gray-200 rounded-full h-2">
                    <div
                      class="bg-blue-600 h-2 rounded-full transition-all duration-300"
                      :class="{ 'animate-pulse': task.status === 'running' }"
                      :style="{ width: task.status === 'running' ? '60%' : '20%' }"
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Task Details Modal -->
    <TaskDetailsModal
      :show="showDetailsModal"
      :task="selectedTask"
      @close="showDetailsModal = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { apiService, type Task } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'
import { useRealtimeStore } from '@/stores/realtime'
import { useResponsive } from '@/composables/useResponsive'
import TaskDetailsModal from '@/components/TaskDetailsModal.vue'
import RealtimeStatus from '@/components/RealtimeStatus.vue'
import MobileTaskCard from '@/components/MobileTaskCard.vue'
import {
  ClipboardDocumentListIcon,
  MagnifyingGlassIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'

const notificationStore = useNotificationStore()
const realtimeStore = useRealtimeStore()
const { isMobile } = useResponsive()

const tasks = ref<Task[]>([])
const isLoading = ref(true)
const selectedStatus = ref('all')
const refreshingTasks = ref(new Set<string>())
const showDetailsModal = ref(false)
const selectedTask = ref<Task | null>(null)

const statusFilters = [
  { value: 'all', label: 'All', activeClass: 'bg-gray-200 text-gray-900' },
  { value: 'pending', label: 'Pending', activeClass: 'bg-yellow-100 text-yellow-800' },
  { value: 'running', label: 'Running', activeClass: 'bg-blue-100 text-blue-800' },
  { value: 'completed', label: 'Completed', activeClass: 'bg-green-100 text-green-800' },
  { value: 'failed', label: 'Failed', activeClass: 'bg-red-100 text-red-800' }
]

const filteredTasks = computed(() => {
  if (selectedStatus.value === 'all') {
    return tasks.value
  }
  return tasks.value.filter(task => task.status === selectedStatus.value)
})

const getStatusStyle = (status: string) => {
  const styles = {
    pending: 'bg-yellow-100 text-yellow-800',
    running: 'bg-blue-100 text-blue-800',
    completed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800'
  }
  return styles[status as keyof typeof styles] || 'bg-gray-100 text-gray-800'
}

const getStatusDotStyle = (status: string) => {
  const styles = {
    pending: 'bg-yellow-400',
    running: 'bg-blue-400',
    completed: 'bg-green-400',
    failed: 'bg-red-400'
  }
  return styles[status as keyof typeof styles] || 'bg-gray-400'
}

const formatDate = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleString()
}

const loadTasks = async () => {
  try {
    isLoading.value = true
    const response = await apiService.getUserTasks()
    if (response.success && response.data) {
      tasks.value = response.data.sort((a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      )
    }
  } catch (error) {
    console.error('Failed to load tasks:', error)
    notificationStore.error('Failed to load tasks', 'Unable to fetch task list')
  } finally {
    isLoading.value = false
  }
}

const refreshTasks = async () => {
  await loadTasks()
  notificationStore.info('Tasks refreshed', 'Task list updated')
}

const refreshTask = async (taskId: string) => {
  try {
    refreshingTasks.value.add(taskId)
    const response = await apiService.getTask(taskId)
    if (response.success && response.data) {
      const index = tasks.value.findIndex(t => t.id === taskId)
      if (index !== -1) {
        tasks.value[index] = response.data
      }
    }
  } catch (error) {
    console.error('Failed to refresh task:', error)
  } finally {
    refreshingTasks.value.delete(taskId)
  }
}

const viewTaskDetails = (task: Task) => {
  selectedTask.value = task
  showDetailsModal.value = true
}

// Watch for real-time task updates
watch(() => realtimeStore.taskUpdates, (taskUpdatesMap) => {
  // Update existing tasks with real-time data
  taskUpdatesMap.forEach((update, taskId) => {
    const index = tasks.value.findIndex(t => t.id === taskId)
    if (index !== -1) {
      // Merge the update with existing task data
      tasks.value[index] = {
        ...tasks.value[index],
        ...update,
        updated_at: update.updated_at || new Date().toISOString()
      }
    } else {
      // Add new task if not in list
      tasks.value.unshift(update as Task)
    }
  })

  // Sort tasks by creation date (newest first)
  tasks.value.sort((a, b) =>
    new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  )
}, { deep: true })

onMounted(() => {
  loadTasks()
})

onUnmounted(() => {
  // Real-time updates are cleaned up automatically by the store
})
</script>