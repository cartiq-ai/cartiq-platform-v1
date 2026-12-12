<template>
  <TransitionRoot as="template" :show="show">
    <Dialog as="div" class="relative z-10" @close="$emit('close')">
      <!-- Backdrop -->
      <TransitionChild
        as="template"
        enter="ease-in-out duration-500"
        enter-from="opacity-0"
        enter-to="opacity-100"
        leave="ease-in-out duration-500"
        leave-from="opacity-100"
        leave-to="opacity-0"
      >
        <div class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" />
      </TransitionChild>

      <div class="fixed inset-0 overflow-hidden">
        <div class="absolute inset-0 overflow-hidden">
          <div class="pointer-events-none fixed inset-y-0 right-0 flex max-w-full pl-10">
            <TransitionChild
              as="template"
              enter="transform transition ease-in-out duration-500 sm:duration-700"
              enter-from="translate-x-full"
              enter-to="translate-x-0"
              leave="transform transition ease-in-out duration-500 sm:duration-700"
              leave-from="translate-x-0"
              leave-to="translate-x-full"
            >
              <DialogPanel class="pointer-events-auto relative w-screen max-w-md">
                <TransitionChild
                  as="template"
                  enter="ease-in-out duration-500"
                  enter-from="opacity-0"
                  enter-to="opacity-100"
                  leave="ease-in-out duration-500"
                  leave-from="opacity-100"
                  leave-to="opacity-0"
                >
                  <div class="absolute left-0 top-0 -ml-8 flex pr-2 pt-4 sm:-ml-10 sm:pr-4">
                    <button
                      type="button"
                      class="rounded-md text-gray-300 hover:text-white focus:outline-none focus:ring-2 focus:ring-white"
                      @click="$emit('close')"
                    >
                      <XMarkIcon class="h-6 w-6" aria-hidden="true" />
                    </button>
                  </div>
                </TransitionChild>

                <div class="flex h-full flex-col overflow-y-scroll bg-white py-6 shadow-xl">
                  <div class="px-4 sm:px-6">
                    <DialogTitle class="text-lg font-medium text-gray-900">
                      Quick Search
                    </DialogTitle>
                  </div>

                  <div class="relative mt-6 flex-1 px-4 sm:px-6">
                    <!-- Search Input -->
                    <div class="mb-6">
                      <div class="relative">
                        <input
                          ref="searchInput"
                          v-model="searchQuery"
                          type="text"
                          class="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent text-lg"
                          placeholder="Search for products..."
                          @keydown.enter="handleSearch"
                        />
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center">
                          <MagnifyingGlassIcon class="h-5 w-5 text-gray-400" />
                        </div>
                      </div>
                    </div>

                    <!-- Search Button -->
                    <button
                      @click="handleSearch"
                      :disabled="!searchQuery.trim() || isSearching"
                      class="w-full btn-primary mb-6 py-3 text-lg disabled:opacity-50"
                    >
                      <div v-if="isSearching" class="loading-spinner h-5 w-5 mr-2"></div>
                      {{ isSearching ? 'Searching...' : 'Search' }}
                    </button>

                    <!-- Recent Searches -->
                    <div v-if="searchHistory.length > 0" class="mb-6">
                      <h3 class="text-sm font-medium text-gray-700 mb-3">Recent Searches</h3>
                      <div class="space-y-2">
                        <button
                          v-for="(item, index) in searchHistory.slice(0, 5)"
                          :key="index"
                          @click="selectHistoryItem(item)"
                          class="w-full text-left p-3 rounded-lg bg-gray-50 hover:bg-gray-100 transition-colors"
                        >
                          <div class="flex items-center">
                            <ClockIcon class="h-4 w-4 text-gray-400 mr-3" />
                            <span class="text-sm text-gray-700">{{ item.query }}</span>
                          </div>
                        </button>
                      </div>
                    </div>

                    <!-- Quick Actions -->
                    <div class="space-y-3">
                      <h3 class="text-sm font-medium text-gray-700">Quick Actions</h3>

                      <button
                        @click="navigateToTasks"
                        class="w-full flex items-center p-3 rounded-lg bg-blue-50 hover:bg-blue-100 transition-colors"
                      >
                        <ClipboardDocumentListIcon class="h-5 w-5 text-blue-600 mr-3" />
                        <span class="text-blue-700 font-medium">View Tasks</span>
                      </button>

                      <button
                        @click="navigateToProfile"
                        class="w-full flex items-center p-3 rounded-lg bg-green-50 hover:bg-green-100 transition-colors"
                      >
                        <UserIcon class="h-5 w-5 text-green-600 mr-3" />
                        <span class="text-green-700 font-medium">Profile Settings</span>
                      </button>
                    </div>
                  </div>
                </div>
              </DialogPanel>
            </TransitionChild>
          </div>
        </div>
      </div>
    </Dialog>
  </TransitionRoot>
</template>

<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Dialog, DialogPanel, DialogTitle, TransitionChild, TransitionRoot } from '@headlessui/vue'
import {
  XMarkIcon,
  MagnifyingGlassIcon,
  ClockIcon,
  ClipboardDocumentListIcon,
  UserIcon
} from '@heroicons/vue/24/outline'

interface Props {
  show: boolean
  searchHistory?: any[]
  isSearching?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  searchHistory: () => [],
  isSearching: false
})

const emit = defineEmits<{
  close: []
  search: [query: string]
}>()

const router = useRouter()
const searchQuery = ref('')
const searchInput = ref<HTMLInputElement>()

// Focus input when modal opens
watch(() => props.show, (show) => {
  if (show) {
    nextTick(() => {
      searchInput.value?.focus()
    })
  }
})

const handleSearch = () => {
  if (!searchQuery.value.trim()) return

  emit('search', searchQuery.value.trim())
  searchQuery.value = ''
  emit('close')
}

const selectHistoryItem = (item: any) => {
  searchQuery.value = item.query
  handleSearch()
}

const navigateToTasks = () => {
  router.push('/tasks')
  emit('close')
}

const navigateToProfile = () => {
  router.push('/profile')
  emit('close')
}
</script>