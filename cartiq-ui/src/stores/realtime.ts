import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiService } from '@/services/api'
import { useAuthStore } from './auth'
import { useNotificationStore } from './notifications'

export interface RealtimeEvent {
  id: string
  type: 'task_update' | 'search_progress' | 'system_message'
  data: any
  timestamp: string
}

export const useRealtimeStore = defineStore('realtime', () => {
  const authStore = useAuthStore()
  const notificationStore = useNotificationStore()

  const isConnected = ref(false)
  const connectionError = ref<string | null>(null)
  const eventSource = ref<EventSource | null>(null)
  const events = ref<RealtimeEvent[]>([])
  const taskUpdates = ref<Map<string, any>>(new Map())

  let reconnectAttempts = 0
  let reconnectTimer: number | null = null
  let maxReconnectAttempts = 5
  let reconnectDelay = 1000 // Start with 1 second delay

  const latestEvents = computed(() => events.value.slice(-50)) // Keep last 50 events

  const connect = () => {
    if (!authStore.isAuthenticated) {
      console.warn('Cannot connect to SSE: not authenticated')
      return
    }

    if (eventSource.value) {
      disconnect()
    }

    try {
      connectionError.value = null
      eventSource.value = apiService.createEventSource('/v1/events/stream')

      eventSource.value.onopen = () => {
        console.log('SSE connection opened')
        isConnected.value = true
        reconnectAttempts = 0
        reconnectDelay = 1000
        connectionError.value = null
      }

      eventSource.value.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          handleEvent(data)
        } catch (error) {
          console.error('Failed to parse SSE event:', error)
        }
      }

      eventSource.value.onerror = (error) => {
        console.error('SSE connection error:', error)
        isConnected.value = false

        if (eventSource.value?.readyState === EventSource.CLOSED) {
          connectionError.value = 'Connection lost'
          scheduleReconnect()
        }
      }

      // Handle specific event types
      eventSource.value.addEventListener('task_update', (event) => {
        try {
          const data = JSON.parse(event.data)
          handleTaskUpdate(data)
        } catch (error) {
          console.error('Failed to parse task update:', error)
        }
      })

      eventSource.value.addEventListener('search_progress', (event) => {
        try {
          const data = JSON.parse(event.data)
          handleSearchProgress(data)
        } catch (error) {
          console.error('Failed to parse search progress:', error)
        }
      })

    } catch (error) {
      console.error('Failed to create SSE connection:', error)
      connectionError.value = 'Failed to connect'
      scheduleReconnect()
    }
  }

  const disconnect = () => {
    if (eventSource.value) {
      eventSource.value.close()
      eventSource.value = null
    }
    isConnected.value = false

    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
  }

  const scheduleReconnect = () => {
    if (reconnectAttempts >= maxReconnectAttempts) {
      console.error('Max reconnection attempts reached')
      connectionError.value = 'Unable to maintain connection'
      return
    }

    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
    }

    reconnectTimer = window.setTimeout(() => {
      console.log(`Attempting to reconnect (attempt ${reconnectAttempts + 1}/${maxReconnectAttempts})`)
      reconnectAttempts++
      reconnectDelay = Math.min(reconnectDelay * 2, 30000) // Max 30 seconds
      connect()
    }, reconnectDelay)
  }

  const handleEvent = (data: any) => {
    const event: RealtimeEvent = {
      id: data.id || Date.now().toString(),
      type: data.type || 'system_message',
      data: data.data || data,
      timestamp: data.timestamp || new Date().toISOString()
    }

    events.value.push(event)

    // Trim events to prevent memory buildup
    if (events.value.length > 200) {
      events.value = events.value.slice(-100)
    }
  }

  const handleTaskUpdate = (data: any) => {
    const { task_id, status, result, error } = data

    if (!task_id) return

    const previousTask = taskUpdates.value.get(task_id)
    taskUpdates.value.set(task_id, {
      id: task_id,
      status,
      result,
      error,
      updated_at: new Date().toISOString(),
      ...data
    })

    // Show notification for status changes
    if (!previousTask || previousTask.status !== status) {
      const taskIdShort = task_id.slice(0, 8)

      switch (status) {
        case 'completed':
          notificationStore.success(
            'Task completed',
            `Task ${taskIdShort} finished successfully`
          )
          break
        case 'failed':
          notificationStore.error(
            'Task failed',
            `Task ${taskIdShort} encountered an error`
          )
          break
        case 'running':
          notificationStore.info(
            'Task started',
            `Task ${taskIdShort} is now running`
          )
          break
      }
    }

    handleEvent({
      id: `task_${task_id}_${Date.now()}`,
      type: 'task_update',
      data,
      timestamp: new Date().toISOString()
    })
  }

  const handleSearchProgress = (data: any) => {
    const { query, progress, stage, results_count } = data

    let message = 'Search in progress...'
    if (stage) {
      message = `${stage}...`
    }
    if (results_count !== undefined) {
      message = `Found ${results_count} results`
    }

    // Only show progress notifications occasionally to avoid spam
    if (progress && (progress === 100 || progress % 25 === 0)) {
      notificationStore.info('Search progress', message)
    }

    handleEvent({
      id: `search_${Date.now()}`,
      type: 'search_progress',
      data,
      timestamp: new Date().toISOString()
    })
  }

  const getTaskUpdate = (taskId: string) => {
    return taskUpdates.value.get(taskId)
  }

  const clearEvents = () => {
    events.value = []
  }

  const clearTaskUpdates = () => {
    taskUpdates.value.clear()
  }

  // Auto-connect when authenticated
  const init = () => {
    if (authStore.isAuthenticated && !isConnected.value) {
      connect()
    }
  }

  // Auto-disconnect when not authenticated
  const cleanup = () => {
    disconnect()
    clearEvents()
    clearTaskUpdates()
  }

  return {
    // State
    isConnected,
    connectionError,
    events,
    taskUpdates,

    // Getters
    latestEvents,

    // Actions
    connect,
    disconnect,
    getTaskUpdate,
    clearEvents,
    clearTaskUpdates,
    init,
    cleanup
  }
})