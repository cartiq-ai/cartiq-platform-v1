<template>
  <div v-if="showStatus" class="flex items-center space-x-2">
    <div
      :class="[
        'w-2 h-2 rounded-full',
        realtimeStore.isConnected ? 'bg-green-400' : 'bg-red-400',
        realtimeStore.isConnected ? 'animate-pulse' : ''
      ]"
    ></div>
    <span class="text-xs text-gray-500">
      {{ realtimeStore.isConnected ? 'Live' : 'Offline' }}
    </span>
  </div>

  <!-- Connection Error Notification -->
  <div
    v-if="realtimeStore.connectionError && showError"
    class="fixed bottom-4 right-4 max-w-sm bg-red-50 border border-red-200 rounded-lg p-3 shadow-lg z-50"
  >
    <div class="flex items-start">
      <div class="flex-shrink-0">
        <ExclamationCircleIcon class="h-5 w-5 text-red-400" />
      </div>
      <div class="ml-3 flex-1">
        <p class="text-sm font-medium text-red-800">Connection Lost</p>
        <p class="mt-1 text-sm text-red-700">{{ realtimeStore.connectionError }}</p>
      </div>
      <div class="ml-4 flex-shrink-0">
        <button
          @click="showError = false"
          class="rounded-md text-red-400 hover:text-red-500 focus:outline-none focus:ring-2 focus:ring-red-500"
        >
          <XMarkIcon class="h-4 w-4" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRealtimeStore } from '@/stores/realtime'
import { ExclamationCircleIcon, XMarkIcon } from '@heroicons/vue/24/outline'

interface Props {
  showStatus?: boolean
}

withDefaults(defineProps<Props>(), {
  showStatus: true
})

const realtimeStore = useRealtimeStore()
const showError = ref(false)

// Show error notification when connection fails
watch(() => realtimeStore.connectionError, (error) => {
  if (error) {
    showError.value = true
  }
})

// Hide error notification when reconnected
watch(() => realtimeStore.isConnected, (connected) => {
  if (connected) {
    showError.value = false
  }
})
</script>