<template>
  <TransitionRoot as="template" :show="show">
    <Dialog as="div" class="relative z-10" @close="$emit('close')">
      <TransitionChild
        as="template"
        enter="ease-out duration-300"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="ease-in duration-200"
        leave-from="opacity-100"
        leave-to="opacity-0"
      >
        <div class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" />
      </TransitionChild>

      <div class="fixed inset-0 z-10 overflow-y-auto">
        <div class="flex min-h-full items-end justify-center p-4 text-center sm:items-center sm:p-0">
          <TransitionChild
            as="template"
            enter="ease-out duration-300"
            enter-from="opacity-0 translate-y-4 sm:translate-y-0 sm:scale-95"
            enter-to="opacity-100 translate-y-0 sm:scale-100"
            leave="ease-in duration-200"
            leave-from="opacity-100 translate-y-0 sm:scale-100"
            leave-to="opacity-0 translate-y-4 sm:translate-y-0 sm:scale-95"
          >
            <DialogPanel class="relative transform overflow-hidden rounded-lg bg-white px-4 pb-4 pt-5 text-left shadow-xl transition-all sm:my-8 sm:w-full sm:max-w-2xl sm:p-6">
              <div>
                <div class="flex items-center justify-between mb-4">
                  <div>
                    <DialogTitle as="h3" class="text-lg font-medium leading-6 text-gray-900">
                      Task Details
                    </DialogTitle>
                    <p class="text-sm text-gray-500 mt-1">
                      Task ID: {{ task?.id }}
                    </p>
                  </div>
                  <button
                    @click="$emit('close')"
                    class="rounded-md text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <XMarkIcon class="h-6 w-6" />
                  </button>
                </div>

                <div v-if="task" class="space-y-6">
                  <!-- Status and Timing -->
                  <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    <div>
                      <dt class="text-sm font-medium text-gray-500">Status</dt>
                      <dd class="mt-1">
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
                      </dd>
                    </div>

                    <div>
                      <dt class="text-sm font-medium text-gray-500">Created</dt>
                      <dd class="mt-1 text-sm text-gray-900">{{ formatDate(task.created_at) }}</dd>
                    </div>

                    <div v-if="task.updated_at !== task.created_at">
                      <dt class="text-sm font-medium text-gray-500">Last Updated</dt>
                      <dd class="mt-1 text-sm text-gray-900">{{ formatDate(task.updated_at) }}</dd>
                    </div>

                    <div v-if="getDuration(task)">
                      <dt class="text-sm font-medium text-gray-500">Duration</dt>
                      <dd class="mt-1 text-sm text-gray-900">{{ getDuration(task) }}</dd>
                    </div>
                  </div>

                  <!-- Error Message -->
                  <div v-if="task.error" class="rounded-md bg-red-50 p-4">
                    <div class="flex">
                      <div class="flex-shrink-0">
                        <ExclamationCircleIcon class="h-5 w-5 text-red-400" />
                      </div>
                      <div class="ml-3">
                        <h3 class="text-sm font-medium text-red-800">Error</h3>
                        <div class="mt-2 text-sm text-red-700">
                          <pre class="whitespace-pre-wrap font-mono text-xs">{{ task.error }}</pre>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Success Result -->
                  <div v-else-if="task.result && task.status === 'completed'" class="rounded-md bg-green-50 p-4">
                    <div class="flex">
                      <div class="flex-shrink-0">
                        <CheckCircleIcon class="h-5 w-5 text-green-400" />
                      </div>
                      <div class="ml-3">
                        <h3 class="text-sm font-medium text-green-800">Task Completed Successfully</h3>
                        <div class="mt-2 text-sm text-green-700">
                          <div v-if="typeof task.result === 'object'">
                            <pre class="whitespace-pre-wrap font-mono text-xs bg-green-100 p-2 rounded">{{ JSON.stringify(task.result, null, 2) }}</pre>
                          </div>
                          <div v-else>
                            {{ task.result }}
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Progress for Running Tasks -->
                  <div v-else-if="['pending', 'running'].includes(task.status)" class="rounded-md bg-blue-50 p-4">
                    <div class="flex">
                      <div class="flex-shrink-0">
                        <ClockIcon class="h-5 w-5 text-blue-400" />
                      </div>
                      <div class="ml-3 flex-1">
                        <h3 class="text-sm font-medium text-blue-800">Task In Progress</h3>
                        <div class="mt-2">
                          <div class="w-full bg-blue-200 rounded-full h-2">
                            <div
                              class="bg-blue-600 h-2 rounded-full transition-all duration-300"
                              :class="{ 'animate-pulse': task.status === 'running' }"
                              :style="{ width: task.status === 'running' ? '60%' : '20%' }"
                            ></div>
                          </div>
                          <p class="mt-1 text-xs text-blue-700">
                            {{ task.status === 'running' ? 'Task is currently running...' : 'Task is queued for execution...' }}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Raw Task Data (for debugging) -->
                  <details class="group">
                    <summary class="cursor-pointer text-sm font-medium text-gray-500 hover:text-gray-700">
                      <span class="inline-flex items-center">
                        <ChevronRightIcon class="h-4 w-4 transition-transform group-open:rotate-90" />
                        Raw Task Data
                      </span>
                    </summary>
                    <div class="mt-2 bg-gray-50 rounded-md p-3">
                      <pre class="text-xs text-gray-700 whitespace-pre-wrap">{{ JSON.stringify(task, null, 2) }}</pre>
                    </div>
                  </details>
                </div>

                <div class="mt-6 flex justify-end space-x-3">
                  <button
                    v-if="['pending', 'running'].includes(task?.status || '')"
                    @click="$emit('refresh', task?.id ?? '')"
                    class="btn-secondary"
                  >
                    <ArrowPathIcon class="h-4 w-4 mr-2" />
                    Refresh
                  </button>
                  <button
                    @click="$emit('close')"
                    class="btn-primary"
                  >
                    Close
                  </button>
                </div>
              </div>
            </DialogPanel>
          </TransitionChild>
        </div>
      </div>
    </Dialog>
  </TransitionRoot>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Dialog, DialogPanel, DialogTitle, TransitionChild, TransitionRoot } from '@headlessui/vue'
import {
  XMarkIcon,
  ExclamationCircleIcon,
  CheckCircleIcon,
  ClockIcon,
  ChevronRightIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'
import type { Task } from '@/services/api'

interface Props {
  show: boolean
  task: Task | null
}

defineProps<Props>()

defineEmits<{
  close: []
  refresh: [taskId: string]
}>()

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

const getDuration = (task: Task) => {
  const created = new Date(task.created_at).getTime()
  const updated = new Date(task.updated_at).getTime()
  const diff = updated - created

  if (diff < 1000) return null

  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)

  if (hours > 0) return `${hours}h ${minutes % 60}m ${seconds % 60}s`
  if (minutes > 0) return `${minutes}m ${seconds % 60}s`
  return `${seconds}s`
}
</script>