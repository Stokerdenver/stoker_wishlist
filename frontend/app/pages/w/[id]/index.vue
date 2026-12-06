<script setup lang="ts">
import type { ItemPublic } from '~/composables/useApi'

const route = useRoute()
const api = useApi()
const toast = useToast()
const { getToken, setToken, clearToken } = useReserveTokens()

const id = computed(() => String(route.params.id))
const loading = ref(true)
const error = ref('')
const wishlist = ref<{ id: string, title: string, items: ItemPublic[] } | null>(null)

const reserveOpen = ref(false)
const reserveItemId = ref<string | null>(null)
const reserveName = ref('')
const reserveLoading = ref(false)

async function load() {
  loading.value = true
  error.value = ''
  try {
    wishlist.value = await api.getPublic(id.value)
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Не удалось загрузить'
    wishlist.value = null
  } finally {
    loading.value = false
  }
}

onMounted(load)

function openReserve(itemId: string) {
  reserveItemId.value = itemId
  reserveName.value = ''
  reserveOpen.value = true
}

async function confirmReserve() {
  if (!reserveItemId.value || !reserveName.value.trim()) return
  reserveLoading.value = true
  try {
    const result = await api.reserve(reserveItemId.value, reserveName.value.trim())
    setToken(reserveItemId.value, result.reserve_token)
    reserveOpen.value = false
    toast.add({ title: 'Забронировано', description: `От имени «${result.reserved_by}»`, color: 'success' })
    await load()
  } catch (e) {
    const status = (e as Error & { status?: number }).status
    toast.add({
      title: status === 409 ? 'Уже занято' : 'Не вышло',
      description: e instanceof Error ? e.message : String(e),
      color: status === 409 ? 'warning' : 'error'
    })
    if (status === 409) await load()
  } finally {
    reserveLoading.value = false
  }
}

async function unreserve(itemId: string) {
  const token = getToken(itemId)
  if (!token) return
  try {
    await api.unreserve(itemId, { reserveToken: token })
    clearToken(itemId)
    toast.add({ title: 'Бронь снята', color: 'success' })
    await load()
  } catch (e) {
    toast.add({
      title: 'Не удалось снять бронь',
      description: e instanceof Error ? e.message : String(e),
      color: 'error'
    })
  }
}

function canUnreserve(itemId: string) {
  return Boolean(getToken(itemId))
}
</script>

<template>
  <div class="space-y-6">
    <div
      v-if="loading"
      class="wl-card space-y-3 p-5"
    >
      <div class="h-6 w-48 animate-pulse rounded bg-zinc-800" />
      <div class="h-24 animate-pulse rounded-xl bg-zinc-900" />
      <div class="h-24 animate-pulse rounded-xl bg-zinc-900" />
    </div>

    <div
      v-else-if="error"
      class="wl-card p-6 text-center"
    >
      <p class="text-zinc-200">
        {{ error }}
      </p>
      <UButton
        class="mt-4"
        color="neutral"
        variant="outline"
        label="Повторить"
        @click="load"
      />
    </div>

    <template v-else-if="wishlist">
      <header class="space-y-2">
        <p class="text-xs font-medium uppercase tracking-wide text-zinc-300">
          Публичный вишлист
        </p>
        <h1 class="text-2xl font-semibold text-zinc-50 sm:text-3xl">
          {{ wishlist.title }}
        </h1>
        <p class="text-sm text-zinc-400">
          Забронируйте подарок и подпишите имя — другие увидят, что он занят.
        </p>
      </header>

      <div
        v-if="wishlist.items.length === 0"
        class="wl-card px-5 py-10 text-center"
      >
        <UIcon
          name="i-lucide-package-open"
          class="mx-auto h-8 w-8 text-zinc-600"
        />
        <p class="mt-3 text-zinc-300">
          Пока нет подарков
        </p>
        <p class="mt-1 text-sm text-zinc-300">
          Владелец ещё ничего не добавил.
        </p>
      </div>

      <div
        v-else
        class="space-y-3"
      >
        <ItemCard
          v-for="item in wishlist.items"
          :key="item.id"
          :item="item"
          mode="public"
          :can-unreserve="canUnreserve(item.id)"
          @reserve="openReserve(item.id)"
          @unreserve="unreserve(item.id)"
        />
      </div>
    </template>

    <UModal v-model:open="reserveOpen">
      <template #content>
        <div class="p-5 sm:p-6">
          <h2 class="text-lg font-semibold text-zinc-50">
            Забронировать подарок
          </h2>
          <p class="mt-1 text-sm text-zinc-400">
            Имя увидят другие гости. С этого устройства можно будет снять бронь.
          </p>
          <form
            class="mt-5 space-y-4"
            @submit.prevent="confirmReserve"
          >
            <UFormField label="Ваше имя">
              <UInput
                v-model="reserveName"
                size="lg"
                placeholder="Тётя Света"
                autofocus
                class="w-full"
              />
            </UFormField>
            <div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
              <UButton
                color="neutral"
                variant="ghost"
                label="Отмена"
                @click="reserveOpen = false"
              />
              <UButton
                type="submit"
                color="primary"
                :loading="reserveLoading"
                :disabled="!reserveName.trim()"
                label="Забронировать"
              />
            </div>
          </form>
        </div>
      </template>
    </UModal>
  </div>
</template>
