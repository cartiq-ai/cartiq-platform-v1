<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <div class="text-center">
        <div class="mx-auto h-12 w-12 bg-primary-600 rounded-lg flex items-center justify-center">
          <span class="text-white font-bold text-xl">C</span>
        </div>
        <h2 class="mt-6 text-3xl font-extrabold text-gray-900">
          Verifying magic link...
        </h2>
      </div>

      <!-- Loading State -->
      <div v-if="isLoading" class="text-center">
        <div class="loading-spinner h-8 w-8 mx-auto mb-4"></div>
        <p class="text-gray-600">Please wait while we verify your magic link...</p>
      </div>

      <!-- Success State -->
      <div v-else-if="success" class="text-center">
        <div class="rounded-md bg-green-50 p-4 mb-6">
          <div class="flex">
            <div class="flex-shrink-0">
              <CheckCircleIcon class="h-5 w-5 text-green-400" />
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-green-800">
                Successfully signed in!
              </h3>
              <div class="mt-2 text-sm text-green-700">
                <p>Redirecting you to your dashboard...</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="text-center">
        <div class="rounded-md bg-red-50 p-4 mb-6">
          <div class="flex">
            <div class="flex-shrink-0">
              <ExclamationCircleIcon class="h-5 w-5 text-red-400" />
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-red-800">
                Verification failed
              </h3>
              <div class="mt-2 text-sm text-red-700">
                <p>{{ error }}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="space-y-4">
          <button
            @click="handleRetry"
            class="btn-primary w-full"
          >
            Try again
          </button>

          <router-link
            to="/login"
            class="btn-secondary w-full inline-block text-center"
          >
            Back to login
          </router-link>
        </div>
      </div>

      <!-- No token error -->
      <div v-else class="text-center">
        <div class="rounded-md bg-yellow-50 p-4 mb-6">
          <div class="flex">
            <div class="flex-shrink-0">
              <ExclamationCircleIcon class="h-5 w-5 text-yellow-400" />
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-yellow-800">
                Invalid magic link
              </h3>
              <div class="mt-2 text-sm text-yellow-700">
                <p>The magic link appears to be missing or invalid.</p>
              </div>
            </div>
          </div>
        </div>

        <router-link
          to="/login"
          class="btn-primary w-full inline-block text-center"
        >
          Request new magic link
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { ExclamationCircleIcon, CheckCircleIcon } from '@heroicons/vue/24/outline'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const notificationStore = useNotificationStore()

const success = ref(false)

const isLoading = computed(() => authStore.isLoading)
const error = computed(() => authStore.error)

const handleRetry = async () => {
  const token = route.query.token as string
  if (token) {
    await verifyToken(token)
  }
}

const verifyToken = async (token: string) => {
  const result = await authStore.verifyMagicLink(token)

  if (result) {
    success.value = true
    notificationStore.success('Welcome back!', 'You have been successfully signed in')

    // Redirect after a short delay
    setTimeout(() => {
      const redirect = (route.query.redirect as string) || '/dashboard'
      router.push(redirect)
    }, 1500)
  }
}

onMounted(async () => {
  const token = route.query.token as string

  if (token) {
    await verifyToken(token)
  }
})
</script>