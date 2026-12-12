<template>
  <div class="card p-6">
    <h3 class="font-semibold text-gray-900 mb-4">MCP API Tokens</h3>

    <div v-if="tokens.length === 0" class="text-sm text-gray-500 mb-3">
      No tokens yet. Generate one from the MCP Connect panel on your dashboard.
    </div>

    <div v-if="tokens.length" class="space-y-2 mb-4">
      <div
        v-for="t in tokens"
        :key="t.id"
        class="flex items-center justify-between py-2 border-b border-gray-100 last:border-0"
      >
        <div>
          <p class="text-sm font-medium text-gray-900">{{ t.name }}</p>
          <p class="text-xs text-gray-500">
            <code class="bg-gray-100 px-1 rounded">{{ t.prefix }}****</code>
            <span class="ml-2 px-1.5 py-0.5 rounded text-xs" :class="t.scope === 'admin' ? 'bg-yellow-100 text-yellow-700' : 'bg-green-100 text-green-700'">
              {{ t.scope }}
            </span>
          </p>
          <p class="text-xs text-gray-400 mt-0.5">
            Created {{ formatDate(t.created_at) }}
            <span v-if="t.last_used_at"> · Last used {{ formatDate(t.last_used_at) }}</span>
          </p>
        </div>
        <button
          @click="revokeToken(t.id)"
          class="text-xs text-red-600 hover:text-red-800 px-2 py-1 rounded hover:bg-red-50 transition-colors"
        >
          Revoke
        </button>
      </div>
    </div>

    <div v-if="showCreate">
      <div class="flex items-center space-x-2 mb-2">
        <input
          v-model="newTokenName"
          type="text"
          placeholder="Token name (e.g. Claude Desktop)"
          class="input-field text-sm flex-1"
        />
        <select v-model="newTokenScope" class="input-field text-sm w-24">
          <option value="public">Public</option>
          <option value="admin">Admin</option>
        </select>
      </div>
      <div class="flex items-center space-x-2">
        <button @click="createToken" :disabled="isCreating" class="btn-primary text-sm">
          {{ isCreating ? 'Creating...' : 'Create' }}
        </button>
        <button @click="showCreate = false" class="btn-secondary text-sm">Cancel</button>
      </div>
      <p v-if="createdToken" class="mt-2 p-2 bg-yellow-50 border border-yellow-200 rounded text-xs">
        <span class="font-medium">Token (shown once):</span>
        <code class="block mt-1 text-yellow-900 break-all">{{ createdToken }}</code>
      </p>
    </div>

    <button v-else @click="showCreate = true" class="btn-secondary text-sm">+ Generate New Token</button>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useNotificationStore } from '@/stores/notifications'

interface Token {
  id: number
  name: string
  prefix: string
  scope: string
  created_at: string
  last_used_at: string | null
}

const notifications = useNotificationStore()
const tokens = ref<Token[]>([])
const showCreate = ref(false)
const newTokenName = ref('')
const newTokenScope = ref('public')
const createdToken = ref('')
const isCreating = ref(false)

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const formatDate = (dateStr: string) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString()
}

const getToken = () => document.cookie.match(/auth_token=([^;]+)/)?.[1] || ''

const fetchTokens = async () => {
  try {
    const res = await fetch(`${API_URL}/v1/users/mcp-tokens`, {
      headers: { Authorization: `Bearer ${getToken()}` },
    })
    if (res.ok) tokens.value = await res.json()
  } catch {}
}

const createToken = async () => {
  isCreating.value = true
  try {
    const res = await fetch(`${API_URL}/v1/users/mcp-tokens`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${getToken()}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: newTokenName.value || 'My AI Client', scope: newTokenScope.value }),
    } as any)
    if (res.ok) {
      const data = await res.json()
      createdToken.value = data.token
      notifications.success('Token created! Copy it now.')
      fetchTokens()
    } else {
      const err = await res.json().catch(() => ({}))
      notifications.error(err.detail || 'Failed to create token')
    }
  } catch {
    notifications.error('Failed to create token')
  } finally {
    isCreating.value = false
  }
}

const revokeToken = async (id: number) => {
  if (!confirm('Revoke this token? It will stop working immediately.')) return
  try {
    const res = await fetch(`${API_URL}/v1/users/mcp-tokens/${id}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${getToken()}` },
    })
    if (res.ok) {
      notifications.success('Token revoked')
      fetchTokens()
    }
  } catch {
    notifications.error('Failed to revoke token')
  }
}

onMounted(fetchTokens)
</script>
