<template>
  <div class="min-h-screen bg-gray-50">
    <div class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <!-- Header -->
      <div class="px-4 py-6 sm:px-0">
        <div class="border-b border-gray-200 pb-5">
          <h1 class="text-3xl font-bold leading-6 text-gray-900">
            Smart Search
          </h1>
          <p class="mt-2 max-w-4xl text-sm text-gray-500">
            Find products with AI-powered search and price comparisons
          </p>
        </div>
      </div>

      <!-- Search Form -->
      <div class="px-4 sm:px-0 mb-8">
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <form @submit.prevent="handleSearch" class="space-y-4">
              <div>
                <label for="search-query" class="block text-sm font-medium text-gray-700">
                  What are you looking for?
                </label>
                <div class="mt-1 relative rounded-md shadow-sm">
                  <input
                    id="search-query"
                    v-model="searchQuery"
                    type="text"
                    class="input-field pr-10"
                    placeholder="e.g., wireless bluetooth headphones under $100"
                    :disabled="isSearching"
                  />
                  <div class="absolute inset-y-0 right-0 pr-3 flex items-center">
                    <MagnifyingGlassIcon class="h-5 w-5 text-gray-400" />
                  </div>
                </div>
              </div>

              <div class="flex justify-between items-center">
                <div class="text-sm text-gray-500">
                  <span v-if="searchHistory.length > 0">
                    Recent:
                    <button
                      v-for="(item, index) in searchHistory.slice(0, 3)"
                      :key="index"
                      @click="searchQuery = item.query"
                      class="ml-2 text-primary-600 hover:text-primary-500"
                    >
                      "{{ item.query.slice(0, 30) }}{{ item.query.length > 30 ? '...' : '' }}"
                    </button>
                  </span>
                </div>
                <button
                  type="submit"
                  :disabled="!searchQuery.trim() || isSearching"
                  class="btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
                >
                  <div v-if="isSearching" class="loading-spinner h-4 w-4 mr-2"></div>
                  <MagnifyingGlassIcon v-else class="h-4 w-4 mr-2" />
                  {{ isSearching ? 'Searching...' : 'Search' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>

      <!-- Search Results -->
      <div v-if="searchResults.length > 0 || isSearching" class="px-4 sm:px-0">
        <div class="bg-white shadow rounded-lg">
          <div class="px-4 py-5 sm:p-6">
            <h2 class="text-lg font-medium text-gray-900 mb-4">
              Search Results
              <span v-if="!isSearching && searchResults.length > 0" class="text-sm font-normal text-gray-500">
                ({{ searchResults.length }} results)
              </span>
            </h2>

            <!-- Loading State -->
            <div v-if="isSearching" class="text-center py-8">
              <div class="loading-spinner h-8 w-8 mx-auto mb-4"></div>
              <p class="text-gray-600">Searching for products...</p>
            </div>

            <!-- Results -->
            <div v-else-if="searchResults.length > 0" class="space-y-4">
              <div
                v-for="result in searchResults"
                :key="result.id"
                class="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-colors duration-200"
              >
                <div class="flex justify-between items-start">
                  <div class="flex-1">
                    <h3 class="text-lg font-medium text-gray-900 mb-2">
                      <a
                        :href="result.url"
                        target="_blank"
                        rel="noopener noreferrer"
                        class="hover:text-primary-600 transition-colors duration-200"
                      >
                        {{ result.title }}
                        <ArrowTopRightOnSquareIcon class="inline h-4 w-4 ml-1" />
                      </a>
                    </h3>
                    <p class="text-gray-600 mb-3">{{ result.description }}</p>
                    <div class="flex items-center space-x-4 text-sm text-gray-500">
                      <span class="flex items-center">
                        <StarIcon class="h-4 w-4 mr-1 text-yellow-400" />
                        Relevance: {{ Math.round(result.relevance_score * 100) }}%
                      </span>
                      <a
                        :href="result.url"
                        target="_blank"
                        rel="noopener noreferrer"
                        class="text-primary-600 hover:text-primary-500"
                      >
                        View Product
                      </a>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- No Results -->
            <div v-else class="text-center py-8">
              <MagnifyingGlassIcon class="mx-auto h-12 w-12 text-gray-400" />
              <h3 class="mt-2 text-sm font-medium text-gray-900">No results found</h3>
              <p class="mt-1 text-sm text-gray-500">Try adjusting your search query.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Search Tips -->
      <div v-if="!isSearching && searchResults.length === 0" class="px-4 sm:px-0 mt-8">
        <div class="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 class="text-lg font-medium text-blue-900 mb-4">Search Tips</h3>
          <ul class="space-y-2 text-sm text-blue-800">
            <li class="flex items-start">
              <span class="flex-shrink-0 h-1.5 w-1.5 bg-blue-600 rounded-full mt-2 mr-3"></span>
              Be specific about what you're looking for (e.g., "wireless bluetooth noise-cancelling headphones")
            </li>
            <li class="flex items-start">
              <span class="flex-shrink-0 h-1.5 w-1.5 bg-blue-600 rounded-full mt-2 mr-3"></span>
              Include price ranges if you have a budget (e.g., "laptop under $800")
            </li>
            <li class="flex items-start">
              <span class="flex-shrink-0 h-1.5 w-1.5 bg-blue-600 rounded-full mt-2 mr-3"></span>
              Mention brands or features you prefer (e.g., "Nike running shoes with cushioning")
            </li>
            <li class="flex items-start">
              <span class="flex-shrink-0 h-1.5 w-1.5 bg-blue-600 rounded-full mt-2 mr-3"></span>
              Use natural language - our AI understands conversational queries
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { apiService, type SearchResult } from '@/services/api'
import { useNotificationStore } from '@/stores/notifications'
import {
  MagnifyingGlassIcon,
  StarIcon,
  ArrowTopRightOnSquareIcon
} from '@heroicons/vue/24/outline'

const route = useRoute()
const notificationStore = useNotificationStore()

const searchQuery = ref('')
const searchResults = ref<SearchResult[]>([])
const searchHistory = ref<any[]>([])
const isSearching = ref(false)

const handleSearch = async () => {
  if (!searchQuery.value.trim()) return

  try {
    isSearching.value = true
    searchResults.value = []

    const response = await apiService.search(searchQuery.value.trim())

    if (response.success && response.data) {
      searchResults.value = response.data
      notificationStore.success('Search completed', `Found ${response.data.length} results`)
    } else {
      notificationStore.error('Search failed', response.message || 'Unable to complete search')
    }
  } catch (error: any) {
    console.error('Search error:', error)
    notificationStore.error('Search failed', 'Unable to connect to search service')
  } finally {
    isSearching.value = false
  }
}

const loadSearchHistory = async () => {
  try {
    const response = await apiService.getSearchHistory()
    if (response.success && response.data) {
      searchHistory.value = response.data
    }
  } catch (error) {
    console.error('Failed to load search history:', error)
  }
}

onMounted(() => {
  loadSearchHistory()

  // Check for query parameter and auto-search
  const queryParam = route.query.q as string
  if (queryParam) {
    searchQuery.value = queryParam
    handleSearch()
  }
})
</script>