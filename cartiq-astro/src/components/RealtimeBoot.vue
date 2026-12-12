<template>
  <span style="display: none" />
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRealtimeStore } from '@/stores/realtime'

onMounted(() => {
  const realtime = useRealtimeStore()
  realtime.connect()
})
</script>
