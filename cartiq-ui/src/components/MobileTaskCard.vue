<template>
  <div
    class="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-3 touch-manipulation"
    :class="{ 'border-blue-300 bg-blue-50': isActive }"
  >
    <div class="flex items-start justify-between mb-3">
      <div class="flex-1 min-w-0">
        <div class="flex items-center space-x-2 mb-2">
          <span class="font-mono text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
            {{ task.id.slice(0, 8) }}
          </span>
          <span :class="[
            'inline-flex items-center px-2 py-1 rounded-full text-xs font-medium',
            getStatusStyle(task.status)
          ]">
            <span :class="[
              'w-1.5 h-1.5 mr-1 rounded-full',
              getStatusDotStyle(task.status)
            ]"></span>
            {{ task.status }}
          </span>
        </div>

        <div class="space-y-1">
          <div class="text-sm text-gray-600">
            <span class="font-medium">Created:</span> {{ formatDate(task.created_at) }}
          </div>
          <div v-if="task.updated_at !== task.created_at" class="text-sm text-gray-600">
            <span class="font-medium">Updated:</span> {{ formatDate(task.updated_at) }}
          </div>
        </div>
      </div>

      <div class="flex items-center space-x-2 ml-3">
        <button
          v-if="['pending', 'running'].includes(task.status)"
          @click="$emit('refresh', task.id)"
          :disabled="isRefreshing"
          class="p-2 text-gray-400 hover:text-gray-600 disabled:opacity-50 rounded-full hover:bg-gray-100 touch-manipulation"
        >
          <ArrowPathIcon :class="{ 'animate-spin': isRefreshing }" class="h-5 w-5" />
        </button>

        <button
          @click="$emit('viewDetails', task)"
          class="p-2 text-primary-600 hover:text-primary-700 rounded-full hover:bg-primary-50 touch-manipulation"
        >
          <EyeIcon class="h-5 w-5" />
        </button>
      </div>
    </div>

    <!-- Progress Bar for Active Tasks -->
    <div v-if="['pending', 'running'].includes(task.status)" class="mb-3">
      <div class="w-full bg-gray-200 rounded-full h-2">
        <div
          class="bg-blue-600 h-2 rounded-full transition-all duration-300"
          :class="{ 'animate-pulse': task.status === 'running' }"
          :style="{ width: task.status === 'running' ? '60%' : '20%' }"
        ></div>
      </div>
    </div>

    <!-- Status Messages -->
    <div v-if="task.error" class="bg-red-50 border border-red-200 rounded-md p-3 mb-3">
      <div class="flex">
        <ExclamationCircleIcon class="h-5 w-5 text-red-400 mt-0.5 mr-2 flex-shrink-0" />
        <div class="text-sm text-red-700">
          <p class="font-medium">Error occurred</p>
          <p class="mt-1 text-xs">{{ task.error.slice(0, 100) }}{{ task.error.length > 100 ? '...' : '' }}</p>
        </div>
      </div>
    </div>

    <div v-else-if="task.result && task.status === 'completed'" class="bg-green-50 border border-green-200 rounded-md p-3 mb-3">
      <div class="flex">
        <CheckCircleIcon class="h-5 w-5 text-green-400 mt-0.5 mr-2 flex-shrink-0" />
        <div class="text-sm text-green-700">
          <p class="font-medium">Task completed successfully</p>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="flex items-center justify-between">
      <div class="text-xs text-gray-500">
        {{ getDuration(task) || 'Just started' }}
      </div>

      <button
        @click="toggleExpanded"
        class="text-xs text-primary-600 hover:text-primary-700 font-medium flex items-center touch-manipulation"
      >
        {{ isExpanded ? 'Less' : 'More' }}
        <ChevronDownIcon :class="{ 'rotate-180': isExpanded }" class="h-4 w-4 ml-1 transition-transform" />
      </button>
    </div>

    <!-- Expanded Details -->
    <div v-if="isExpanded" class="mt-3 pt-3 border-t border-gray-200">
      <div class="text-xs text-gray-600 space-y-2">
        <div><span class="font-medium">Task ID:</span> {{ task.id }}</div>
        <div v-if="task.result && typeof task.result === 'object'">
          <span class="font-medium">Result:</span>
          <pre class="mt-1 bg-gray-50 p-2 rounded text-xs overflow-x-auto">{{ JSON.stringify(task.result, null, 2).slice(0, 200) }}{{ JSON.stringify(task.result, null, 2).length > 200 ? '...' : '' }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import {
  ArrowPathIcon,
  EyeIcon,
  ExclamationCircleIcon,
  CheckCircleIcon,
  ChevronDownIcon
} from '@heroicons/vue/24/outline'
import type { Task } from '@/services/api'

interface Props {
  task: Task
  isActive?: boolean
  isRefreshing?: boolean
}

defineProps<Props>()

defineEmits<{
  refresh: [taskId: string]
  viewDetails: [task: Task]
}>()

const isExpanded = ref(false)

const toggleExpanded = () => {
  isExpanded.value = !isExpanded.value
}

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
  const now = new Date()
  const diffInSeconds = Math.floor((now.getTime() - date.getTime()) / 1000)

  if (diffInSeconds < 60) return 'Just now'
  if (diffInSeconds < 3600) return `${Math.floor(diffInSeconds / 60)}m ago`
  if (diffInSeconds < 86400) return `${Math.floor(diffInSeconds / 3600)}h ago`
  return `${Math.floor(diffInSeconds / 86400)}d ago`
}

const getDuration = (task: Task) => {
  const created = new Date(task.created_at).getTime()
  const updated = new Date(task.updated_at).getTime()
  const diff = updated - created

  if (diff < 1000) return null

  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)

  if (minutes > 0) return `${minutes}m ${seconds % 60}s`
  return `${seconds}s`
}
</script>

<style scoped>
.touch-manipulation {
  touch-action: manipulation;
}
</style>