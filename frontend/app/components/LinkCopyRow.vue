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
      ? 'border-primary/40 bg-primary/10'
      : 'border-white/10 bg-zinc-900/60'"
  >
    <slot name="alert" />
    <div class="mb-2 flex items-center justify-between gap-2">
      <p class="text-xs font-medium uppercase tracking-wide text-zinc-300">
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
    <p class="break-all font-mono text-sm text-zinc-100">
      {{ value }}
    </p>
    <p
      v-if="hint"
      class="mt-2 text-xs leading-relaxed text-zinc-300"
    >
      {{ hint }}
    </p>
  </div>
</template>
