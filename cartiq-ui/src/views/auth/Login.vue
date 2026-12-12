<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <div>
        <div class="mx-auto h-12 w-12 bg-primary-600 rounded-lg flex items-center justify-center">
          <span class="text-white font-bold text-xl">C</span>
        </div>
        <h2 class="mt-6 text-center text-3xl font-extrabold text-gray-900">
          Sign in to CartIQ
        </h2>
        <p class="mt-2 text-center text-sm text-gray-600">
          Enter your email to receive a magic link
        </p>
      </div>

      <form class="mt-8 space-y-6" @submit.prevent="handleSubmit">
        <div>
          <label for="email" class="sr-only">Email address</label>
          <input
            id="email"
            v-model="email"
            name="email"
            type="email"
            autocomplete="email"
            required
            class="input-field"
            :class="{ 'border-red-300 focus:ring-red-500 focus:border-red-500': !!error }"
            placeholder="Email address"
            :disabled="isLoading"
          />
        </div>

        <div v-if="error" class="rounded-md bg-red-50 p-4">
          <div class="flex">
            <div class="flex-shrink-0">
              <ExclamationCircleIcon class="h-5 w-5 text-red-400" />
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-red-800">
                {{ error }}
              </h3>
            </div>
          </div>
        </div>

        <div v-if="success" class="rounded-md bg-green-50 p-4">
          <div class="flex">
            <div class="flex-shrink-0">
              <CheckCircleIcon class="h-5 w-5 text-green-400" />
            </div>
            <div class="ml-3">
              <h3 class="text-sm font-medium text-green-800">
                Magic link sent! Check your email.
              </h3>
              <div class="mt-2 text-sm text-green-700">
                <p>Click the link in your email to sign in. The link will expire in 15 minutes.</p>
              </div>
            </div>
          </div>
        </div>

        <div>
          <button
            type="submit"
            :disabled="isLoading || !email.trim() || success"
            class="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
          >
            <div v-if="isLoading" class="loading-spinner h-5 w-5 mr-2"></div>
            {{ isLoading ? 'Sending...' : success ? 'Magic link sent!' : 'Send magic link' }}
          </button>
        </div>

        <div class="text-center">
          <router-link
            to="/"
            class="text-primary-600 hover:text-primary-500 text-sm font-medium"
          >
            ← Back to home
          </router-link>
        </div>
      </form>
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

const email = ref('')
const success = ref(false)

const isLoading = computed(() => authStore.isLoading)
const error = computed(() => authStore.error)

const handleSubmit = async () => {
  if (!email.value.trim()) return

  const result = await authStore.sendMagicLink(email.value.trim())

  if (result) {
    success.value = true
    notificationStore.success('Magic link sent', 'Check your email for the login link')
  }
}

onMounted(() => {
  // Clear any previous auth errors
  authStore.clearAuth()

  // If user is already authenticated, redirect to dashboard
  if (authStore.isAuthenticated) {
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  }
})
</script>