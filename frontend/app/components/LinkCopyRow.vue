<script setup lang="ts">
import { copyText } from '~/utils/format'

const props = defineProps<{
  label: string
  value: string
  hint?: string
  tone?: 'public' | 'admin'
}>()

const toast = useToast()
const copied = ref(false)

async function copy() {
  const ok = await copyText(props.value)
  copied.value = ok
  toast.add({
    title: ok ? 'Скопировано' : 'Не удалось скопировать',
    color: ok ? 'success' : 'error'
  })
  if (ok) {
    setTimeout(() => {
      copied.value = false
    }, 1500)
  }
}
</script>

<template>
  <div
    class="rounded-xl border p-3 sm:p-4"
    :class="tone === 'admin'
      ? 'border-amber-400/20 bg-amber-400/5'
      : 'border-white/6 bg-zinc-900/60'"
  >
    <div class="mb-2 flex items-center justify-between gap-2">
      <p class="text-xs font-medium uppercase tracking-wide text-zinc-500">
        {{ label }}
      </p>
      <UButton
        size="xs"
        :color="copied ? 'success' : 'neutral'"
        :variant="copied ? 'soft' : 'outline'"
        :icon="copied ? 'i-lucide-check' : 'i-lucide-copy'"
        :label="copied ? 'Готово' : 'Копировать'"
        @click="copy"
      />
    </div>
    <p class="break-all font-mono text-sm text-zinc-200">
      {{ value }}
    </p>
    <p
      v-if="hint"
      class="mt-2 text-xs text-zinc-500"
    >
      {{ hint }}
    </p>
  </div>
</template>
