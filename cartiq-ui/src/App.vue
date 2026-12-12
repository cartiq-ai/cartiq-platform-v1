<template>
  <div id="app" class="min-h-screen bg-gray-50">
    <NavBar v-if="!isPublicRoute" />

    <main :class="{ 'pt-16': !isPublicRoute }">
      <router-view />
    </main>

    <!-- Global notifications -->
    <TransitionGroup name="notification" tag="div" class="fixed top-4 right-4 space-y-2 z-50">
      <div
        v-for="notification in notifications"
        :key="notification.id"
        :class="[
          'max-w-sm bg-white rounded-lg shadow-lg border p-4',
          {
            'border-green-200 bg-green-50': notification.type === 'success',
            'border-red-200 bg-red-50': notification.type === 'error',
            'border-blue-200 bg-blue-50': notification.type === 'info'
          }
        ]"
      >
        <div class="flex items-start">
          <div class="flex-shrink-0">
            <CheckCircleIcon v-if="notification.type === 'success'" class="h-5 w-5 text-green-400" />
            <ExclamationCircleIcon v-else-if="notification.type === 'error'" class="h-5 w-5 text-red-400" />
            <InformationCircleIcon v-else class="h-5 w-5 text-blue-400" />
          </div>
          <div class="ml-3 w-0 flex-1 pt-0.5">
            <p class="text-sm font-medium text-gray-900">{{ notification.title }}</p>
            <p v-if="notification.message" class="mt-1 text-sm text-gray-500">{{ notification.message }}</p>
          </div>
          <div class="ml-4 flex-shrink-0 flex">
            <button
              @click="removeNotification(notification.id)"
              class="rounded-md inline-flex text-gray-400 hover:text-gray-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <XMarkIcon class="h-5 w-5" />
            </button>
          </div>
        </div>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { useRealtimeStore } from '@/stores/realtime'
import NavBar from '@/components/layout/NavBar.vue'
import {
  CheckCircleIcon,
  ExclamationCircleIcon,
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/vue/24/outline'

const route = useRoute()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()
const realtimeStore = useRealtimeStore()

const isPublicRoute = computed(() => {
  return route.meta.public === true
})

const notifications = computed(() => notificationStore.notifications)

const removeNotification = (id: string) => {
  notificationStore.removeNotification(id)
}

// Watch authentication status to manage real-time connections
watch(() => authStore.isAuthenticated, (isAuthenticated) => {
  if (isAuthenticated) {
    realtimeStore.init()
  } else {
    realtimeStore.cleanup()
  }
}, { immediate: true })

onMounted(async () => {
  // Initialize authentication if token exists
  if (authStore.token && !authStore.user) {
    await authStore.init()
  }
})

onUnmounted(() => {
  realtimeStore.cleanup()
})
</script>

<style scoped>
.notification-enter-active,
.notification-leave-active {
  transition: all 0.3s ease;
}

.notification-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.notification-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

.notification-move {
  transition: transform 0.3s ease;
}
</style>