import { ref, computed, onMounted, onUnmounted } from 'vue'

export function useResponsive() {
  const windowWidth = ref(0)

  const updateWindowWidth = () => {
    windowWidth.value = window.innerWidth
  }

  onMounted(() => {
    updateWindowWidth()
    window.addEventListener('resize', updateWindowWidth)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', updateWindowWidth)
  })

  const isMobile = computed(() => windowWidth.value < 640) // sm breakpoint
  const isTablet = computed(() => windowWidth.value >= 640 && windowWidth.value < 1024) // sm to lg
  const isDesktop = computed(() => windowWidth.value >= 1024) // lg and above

  const breakpoint = computed(() => {
    if (windowWidth.value < 640) return 'mobile'
    if (windowWidth.value < 768) return 'sm'
    if (windowWidth.value < 1024) return 'md'
    if (windowWidth.value < 1280) return 'lg'
    if (windowWidth.value < 1536) return 'xl'
    return '2xl'
  })

  return {
    windowWidth,
    isMobile,
    isTablet,
    isDesktop,
    breakpoint
  }
}