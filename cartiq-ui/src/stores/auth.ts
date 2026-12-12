import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiService, type AuthResponse } from '@/services/api'

export interface User {
  id: number
  email: string
  name: string
  is_active: boolean
  created_at: string
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('auth_token'))
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const isAuthenticated = computed(() => !!token.value && !!user.value)

  const setAuth = (authData: AuthResponse) => {
    token.value = authData.access_token
    user.value = authData.user
    localStorage.setItem('auth_token', authData.access_token)
    error.value = null
  }

  const clearAuth = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('auth_token')
    error.value = null
  }

  const sendMagicLink = async (email: string): Promise<boolean> => {
    try {
      isLoading.value = true
      error.value = null

      const response = await apiService.sendMagicLink(email)

      if (response.success) {
        return true
      } else {
        error.value = response.message || 'Failed to send magic link'
        return false
      }
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Failed to send magic link'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const verifyMagicLink = async (magicToken: string): Promise<boolean> => {
    try {
      isLoading.value = true
      error.value = null

      const response = await apiService.verifyMagicLink(magicToken)

      if (response.success && response.data) {
        setAuth(response.data)
        return true
      } else {
        error.value = response.message || 'Invalid or expired magic link'
        return false
      }
    } catch (err: any) {
      error.value = err.response?.data?.message || 'Invalid or expired magic link'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const getCurrentUser = async (): Promise<void> => {
    if (!token.value) return

    try {
      isLoading.value = true
      const response = await apiService.getCurrentUser()

      if (response.success && response.data) {
        user.value = response.data
      } else {
        clearAuth()
      }
    } catch (err) {
      clearAuth()
    } finally {
      isLoading.value = false
    }
  }

  const logout = () => {
    clearAuth()
  }

  const init = async () => {
    if (token.value) {
      await getCurrentUser()
    }
  }

  return {
    // State
    user,
    token,
    isLoading,
    error,

    // Getters
    isAuthenticated,

    // Actions
    sendMagicLink,
    verifyMagicLink,
    getCurrentUser,
    logout,
    clearAuth,
    init,
  }
})