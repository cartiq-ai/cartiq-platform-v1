<script setup lang="ts">
import { useNotificationStore } from '@/stores/notifications';
import { TransitionGroup } from 'vue';

const notifications = useNotificationStore();

const borderColors: Record<string, string> = {
  success: 'border-green-500',
  error: 'border-red-500',
  info: 'border-blue-500',
  warning: 'border-yellow-500',
};
</script>

<template>
  <div class="fixed top-4 right-4 z-50 space-y-2 w-96 max-w-[calc(100vw-2rem)]">
    <TransitionGroup name="notification">
      <div
        v-for="n in notifications.notifications"
        :key="n.id"
        :class="[
          'card p-4 border-l-4 shadow-lg cursor-pointer',
          borderColors[n.type] || 'border-gray-300',
        ]"
        @click="notifications.removeNotification(n.id)"
      >
        <div class="flex justify-between items-start">
          <div>
            <p class="font-medium text-sm">{{ n.title }}</p>
            <p v-if="n.message" class="text-xs text-gray-500 mt-1">{{ n.message }}</p>
          </div>
          <button
            class="text-gray-400 hover:text-gray-600 text-sm ml-2"
            @click.stop="notifications.removeNotification(n.id)"
          >
            x
          </button>
        </div>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.notification-enter-active,
.notification-leave-active {
  transition: all 0.3s ease;
}
.notification-enter-from {
  opacity: 0;
  transform: translateX(30px);
}
.notification-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
