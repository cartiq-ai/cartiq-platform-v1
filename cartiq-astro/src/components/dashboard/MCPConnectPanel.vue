<template>
  <div class="card p-6 mb-8">
    <div class="flex items-center space-x-2 mb-4">
      <svg class="w-5 h-5 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
      </svg>
      <h2 class="text-lg font-semibold text-gray-900">Connect to Your AI Assistant</h2>
    </div>
    <p class="text-sm text-gray-600 mb-4">
      Use CartIQ's MCP server to give Claude, Cursor, ChatGPT, and other AI tools direct access to your shopping search.
    </p>

    <div v-if="!tokens.length" class="mb-6">
      <p class="text-sm text-gray-500 mb-3">Generate an API token to get started.</p>
      <button @click="generateToken" :disabled="isGenerating" class="btn-primary text-sm">
        <span v-if="isGenerating" class="loading-spinner inline-block w-4 h-4 mr-2"></span>
        {{ isGenerating ? 'Generating...' : 'Generate API Token' }}
      </button>
      <p v-if="newToken" class="mt-3 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
        <span class="text-xs font-medium text-yellow-800">Your token (shown once):</span>
        <code class="block mt-1 text-xs text-yellow-900 break-all">{{ newToken }}</code>
      </p>
    </div>

    <div v-if="tokens.length">
      <p class="text-sm font-medium text-gray-700 mb-3">Choose your AI platform:</p>
      <div class="flex flex-wrap gap-2 mb-4">
        <button
          v-for="platform in platforms"
          :key="platform.key"
          @click="selectedPlatform = platform.key"
          :class="[
            'px-3 py-2 rounded-lg text-sm font-medium transition-colors',
            selectedPlatform === platform.key
              ? 'bg-primary-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          ]"
        >
          {{ platform.name }}
        </button>
      </div>

      <div v-if="selectedPlatform" class="mb-4">
        <p class="text-xs font-medium text-gray-500 uppercase mb-2">Install Steps</p>
        <ol class="text-sm text-gray-600 space-y-1 mb-3">
          <li v-for="(step, i) in currentPlatform?.install_steps" :key="i" class="flex items-start space-x-2">
            <span class="text-primary-600 font-medium">{{ i + 1 }}.</span>
            <span>{{ step }}</span>
          </li>
        </ol>
        <p v-if="currentPlatform?.note" class="text-xs text-yellow-600 bg-yellow-50 p-2 rounded mb-3">{{ currentPlatform.note }}</p>

        <p class="text-xs font-medium text-gray-500 uppercase mb-2">Config</p>
        <div class="relative">
          <pre class="bg-gray-900 text-gray-100 p-4 rounded-lg text-xs overflow-x-auto"><code>{{ currentConfigSnippet }}</code></pre>
          <button
            @click="copyConfig"
            class="absolute top-2 right-2 p-1.5 bg-gray-700 hover:bg-gray-600 rounded text-xs text-white transition-colors"
            :title="copied ? 'Copied!' : 'Copy'"
          >
            <svg v-if="!copied" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
            <svg v-else class="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
            </svg>
          </button>
        </div>
      </div>
    </div>

    <div class="mt-4 pt-4 border-t border-gray-100">
      <p class="text-xs text-gray-500 mb-2">Available tools:</p>
      <div class="flex flex-wrap gap-1">
        <span v-for="tool in toolsList" :key="tool.name" class="text-xs px-2 py-0.5 rounded bg-gray-100 text-gray-600">
          {{ tool.name }}
          <span v-if="tool.scope === 'admin'" class="text-yellow-600 ml-0.5">(admin)</span>
        </span>
      </div>
      <p class="text-xs text-gray-400 mt-2">
        Tip: Create separate tokens for each AI tool and revoke them anytime from your profile.
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useNotificationStore } from '@/stores/notifications'

interface Platform {
  key: string
  name: string
  icon: string
  install_steps: string[]
  note?: string
  config: Record<string, any>
}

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
const platforms = ref<Platform[]>([])
const toolsList = ref<{ name: string; scope: string }[]>([])
const selectedPlatform = ref<string>('')
const newToken = ref<string>('')
const isGenerating = ref(false)
const copied = ref(false)

const currentPlatform = computed(() => platforms.value.find((p) => p.key === selectedPlatform.value))

const currentConfigSnippet = computed(() => {
  if (!currentPlatform.value) return ''
  const config = JSON.parse(JSON.stringify(currentPlatform.value.config))
  const configStr = JSON.stringify(config, null, 2)
  if (newToken.value) return configStr.replace('<TOKEN>', newToken.value)
  const firstToken = tokens.value[0]
  if (firstToken) return configStr.replace('<TOKEN>', `${firstToken.prefix}****`)
  return configStr
})

const generateToken = async () => {
  isGenerating.value = true
  try {
    const token = document.cookie.match(/auth_token=([^;]+)/)?.[1] || ''
      const res = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/v1/users/mcp-tokens`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: 'My AI Client', scope: 'public' }),
      } as any)
      if (res.ok) {
        const data = await res.json()
        newToken.value = data.token
        notifications.success('Token generated! Copy it now — it won\'t be shown again.')
        tokens.value = [{ id: data.id, name: data.name, prefix: data.prefix, scope: data.scope, created_at: new Date().toISOString(), last_used_at: null }]
      } else {
        const err = await res.json().catch(() => ({}))
        notifications.error(err.detail || 'Failed to generate token')
      }
  } catch {
    notifications.error('Failed to generate token')
  } finally {
    isGenerating.value = false
  }
}

const copyConfig = async () => {
  try {
    await navigator.clipboard.writeText(currentConfigSnippet.value)
    copied.value = true
    notifications.success('Config copied to clipboard!')
    setTimeout(() => (copied.value = false), 2000)
  } catch {
    notifications.error('Failed to copy')
  }
}

onMounted(async () => {
  try {
    const token = document.cookie.match(/auth_token=([^;]+)/)?.[1] || ''
    const res = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/v1/users/mcp-config`, {
      headers: { Authorization: `Bearer ${token}` },
    })
    if (res.ok) {
      const data = await res.json()
      tokens.value = data.tokens || []
      platforms.value = Object.entries(data.platforms || {}).map(([key, val]: [string, any]) => ({
        key,
        name: val.name,
        icon: val.icon,
        install_steps: val.install_steps,
        note: val.note,
        config: val.config,
      }))
      toolsList.value = data.tools_list || []
      if (platforms.value.length) selectedPlatform.value = platforms.value[0].key
    }
  } catch {}
})
</script>
