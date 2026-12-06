<script setup lang="ts">
import type { ItemAdmin, WishlistAdmin } from '~/composables/useApi'

const route = useRoute()
const api = useApi()
const toast = useToast()
const { editKey, syncFromHash, setHashKey } = useEditKeyFromHash()
const { remember } = useLocalWishlists()

const id = computed(() => String(route.params.id))
const loading = ref(true)
const error = ref('')
const wishlist = ref<WishlistAdmin | null>(null)

const formOpen = ref(false)
const editingId = ref<string | null>(null)
const form = reactive({
  title: '',
  url: '',
  price_approx: '' as string,
  note: '',
  image_url: ''
})
const ogLoading = ref(false)
const ogHint = ref('')
const saving = ref(false)

const origin = computed(() => (import.meta.client ? window.location.origin : ''))

async function load() {
  if (!editKey.value) {
    error.value = 'В админ-ссылке нет ключа. Откройте ссылку вида /w/.../edit#key=...'
    loading.value = false
    return
  }
  loading.value = true
  error.value = ''
  try {
    wishlist.value = await api.getAdmin(id.value, editKey.value)
    remember({
      id: wishlist.value.id,
      title: wishlist.value.title,
      editKey: editKey.value,
      createdAt: new Date().toISOString(),
      publicPath: `/w/${wishlist.value.id}`,
      adminPath: `/w/${wishlist.value.id}/edit`
    })
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Нет доступа'
    wishlist.value = null
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  syncFromHash()
  // Support ?key= accidentally pasted — migrate into hash once
  if (!editKey.value && import.meta.client) {
    const q = route.query.key
    if (typeof q === 'string' && q) {
      setHashKey(q)
      const url = new URL(window.location.href)
      url.searchParams.delete('key')
      history.replaceState(null, '', `${url.pathname}${url.search}${window.location.hash}`)
    }
  }
  await load()
})

function resetForm() {
  editingId.value = null
  form.title = ''
  form.url = ''
  form.price_approx = ''
  form.note = ''
  form.image_url = ''
  ogHint.value = ''
}

function openCreate() {
  resetForm()
  formOpen.value = true
}

function openEdit(item: ItemAdmin) {
  editingId.value = item.id
  form.title = item.title
  form.url = item.url || ''
  form.price_approx = item.price_approx == null ? '' : String(item.price_approx)
  form.note = item.note || ''
  form.image_url = item.image_url || ''
  ogHint.value = ''
  formOpen.value = true
}

async function pullOg() {
  const url = form.url.trim()
  if (!url) {
    toast.add({ title: 'Сначала вставьте ссылку на товар', color: 'warning' })
    return
  }
  ogLoading.value = true
  ogHint.value = ''
  try {
    const result = await api.fetchOg(url)
    if (!result.ok) {
      ogHint.value = result.error || 'Не удалось прочитать страницу'
      return
    }
    if (result.title && !form.title.trim()) form.title = result.title
    else if (result.title) form.title = form.title || result.title
    if (result.image) form.image_url = result.image
    if (result.description && !form.note.trim()) form.note = result.description.slice(0, 280)
    ogHint.value = 'Подставили данные из Open Graph. Можно поправить вручную.'
  } catch (e) {
    ogHint.value = e instanceof Error ? e.message : 'Ошибка OG-запроса'
  } finally {
    ogLoading.value = false
  }
}

async function saveItem() {
  if (!editKey.value) return
  if (!form.title.trim()) {
    toast.add({ title: 'Нужно название', color: 'warning' })
    return
  }
  saving.value = true
  try {
    const payload: Record<string, unknown> = {
      title: form.title.trim(),
      url: form.url.trim() || null,
      note: form.note.trim() || null,
      image_url: form.image_url.trim() || null,
      currency: 'RUB'
    }
    const price = form.price_approx.trim()
    payload.price_approx = price === '' ? null : Number(price.replace(',', '.'))
    if (payload.price_approx !== null && Number.isNaN(payload.price_approx as number)) {
      toast.add({ title: 'Цена должна быть числом', color: 'warning' })
      saving.value = false
      return
    }

    if (editingId.value) {
      await api.updateItem(id.value, editingId.value, editKey.value, payload)
      toast.add({ title: 'Сохранено', color: 'success' })
    } else {
      await api.addItem(id.value, editKey.value, payload)
      toast.add({ title: 'Подарок добавлен', color: 'success' })
    }
    formOpen.value = false
    resetForm()
    await load()
  } catch (e) {
    toast.add({
      title: 'Не удалось сохранить',
      description: e instanceof Error ? e.message : String(e),
      color: 'error'
    })
  } finally {
    saving.value = false
  }
}

async function removeItem(item: ItemAdmin) {
  if (!editKey.value) return
  if (!confirm(`Удалить «${item.title}»?`)) return
  try {
    await api.deleteItem(id.value, item.id, editKey.value)
    toast.add({ title: 'Удалено', color: 'success' })
    await load()
  } catch (e) {
    toast.add({
      title: 'Не удалось удалить',
      description: e instanceof Error ? e.message : String(e),
      color: 'error'
    })
  }
}

async function clearReservation(item: ItemAdmin) {
  if (!editKey.value) return
  try {
    await api.unreserve(item.id, { editKey: editKey.value })
    toast.add({ title: 'Бронь сброшена', color: 'success' })
    await load()
  } catch (e) {
    toast.add({
      title: 'Не удалось сбросить',
      description: e instanceof Error ? e.message : String(e),
      color: 'error'
    })
  }
}

const publicUrl = computed(() => `${origin.value}/w/${id.value}`)
const adminUrl = computed(() => {
  if (!editKey.value) return `${origin.value}/w/${id.value}/edit`
  return `${origin.value}/w/${id.value}/edit#key=${encodeURIComponent(editKey.value)}`
})
</script>

<template>
  <div class="space-y-6">
    <div
      v-if="loading"
      class="wl-card space-y-3 p-5"
    >
      <div class="h-6 w-56 animate-pulse rounded bg-zinc-800" />
      <div class="h-32 animate-pulse rounded-xl bg-zinc-900" />
    </div>

    <div
      v-else-if="error"
      class="wl-card space-y-3 p-6"
    >
      <h1 class="text-lg font-semibold text-zinc-50">
        Нет доступа к редактору
      </h1>
      <p class="text-sm text-zinc-400">
        {{ error }}
      </p>
      <UButton
        to="/"
        color="neutral"
        variant="outline"
        label="На главную"
      />
    </div>

    <template v-else-if="wishlist">
      <header class="space-y-3">
        <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p class="text-xs font-medium uppercase tracking-wide text-primary">
              Редактор
            </p>
            <h1 class="mt-1 text-2xl font-semibold text-zinc-50 sm:text-3xl">
              {{ wishlist.title }}
            </h1>
            <p
              v-if="wishlist.hide_reservations"
              class="mt-2 text-sm text-zinc-400"
            >
              Сюрприз включён: статусы броней на этой странице скрыты.
            </p>
          </div>
          <UButton
            color="primary"
            size="lg"
            icon="i-lucide-plus"
            label="Добавить подарок"
            class="shrink-0"
            @click="openCreate"
          />
        </div>
      </header>

      <div class="grid gap-3 sm:grid-cols-2">
        <LinkCopyRow
          label="Публичная"
          :value="publicUrl"
          tone="public"
        />
        <LinkCopyRow
          label="Админ"
          :value="adminUrl"
          hint="Храните у себя"
          tone="admin"
        />
      </div>

      <div
        v-if="wishlist.items.length === 0"
        class="wl-card px-5 py-10 text-center"
      >
        <UIcon
          name="i-lucide-list-plus"
          class="mx-auto h-8 w-8 text-zinc-600"
        />
        <p class="mt-3 text-zinc-300">
          Список пуст
        </p>
        <p class="mt-1 text-sm text-zinc-300">
          Добавьте первый подарок — можно вставить ссылку с маркетплейса.
        </p>
        <UButton
          class="mt-5"
          color="primary"
          icon="i-lucide-plus"
          label="Добавить"
          @click="openCreate"
        />
      </div>

      <div
        v-else
        class="space-y-3"
      >
        <ItemCard
          v-for="item in wishlist.items"
          :key="item.id"
          :item="item"
          mode="admin"
          :hide-reservation="wishlist.hide_reservations"
          @edit="openEdit(item)"
          @remove="removeItem(item)"
          @clear="clearReservation(item)"
        />
      </div>
    </template>

    <UModal v-model:open="formOpen">
      <template #content>
        <div class="max-h-[90dvh] overflow-y-auto p-5 sm:p-6">
          <h2 class="text-lg font-semibold text-zinc-50">
            {{ editingId ? 'Изменить подарок' : 'Новый подарок' }}
          </h2>
          <form
            class="mt-5 space-y-4"
            @submit.prevent="saveItem"
          >
            <UFormField
              label="Ссылка на товар"
              hint="Маркетплейсы иногда блокируют превью — тогда заполните поля вручную"
            >
              <div class="flex flex-col gap-2 sm:flex-row">
                <UInput
                  v-model="form.url"
                  size="lg"
                  placeholder="https://example.com/product"
                  class="w-full"
                />
                <UButton
                  type="button"
                  color="neutral"
                  variant="outline"
                  size="lg"
                  :loading="ogLoading"
                  icon="i-lucide-wand-sparkles"
                  label="Из ссылки"
                  class="shrink-0"
                  @click="pullOg"
                />
              </div>
            </UFormField>

            <p
              v-if="ogHint"
              class="text-xs text-zinc-400"
            >
              {{ ogHint }}
            </p>

            <div
              v-if="form.image_url"
              class="overflow-hidden rounded-xl border border-white/6"
            >
              <img
                :src="form.image_url"
                alt="Превью"
                class="max-h-40 w-full object-cover"
                referrerpolicy="no-referrer"
              >
            </div>

            <UFormField label="Название">
              <UInput
                v-model="form.title"
                size="lg"
                placeholder="Наушники"
                class="w-full"
              />
            </UFormField>

            <UFormField
              label="Примерная цена"
              hint="Необязательно, ₽"
            >
              <UInput
                v-model="form.price_approx"
                size="lg"
                inputmode="decimal"
                placeholder="3500"
                class="w-full"
              />
            </UFormField>

            <UFormField
              label="Заметка"
              hint="Размер, цвет, магазин…"
            >
              <UTextarea
                v-model="form.note"
                :rows="3"
                autoresize
                class="w-full"
              />
            </UFormField>

            <UFormField
              label="Картинка (URL)"
              hint="Можно оставить пустым"
            >
              <UInput
                v-model="form.image_url"
                size="lg"
                placeholder="https://example.com/product"
                class="w-full"
              />
            </UFormField>

            <div class="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
              <UButton
                type="button"
                color="neutral"
                variant="ghost"
                label="Отмена"
                @click="formOpen = false"
              />
              <UButton
                type="submit"
                color="primary"
                :loading="saving"
                :label="editingId ? 'Сохранить' : 'Добавить'"
              />
            </div>
          </form>
        </div>
      </template>
    </UModal>
  </div>
</template>
