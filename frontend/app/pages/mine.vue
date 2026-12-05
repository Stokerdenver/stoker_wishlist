<script setup lang="ts">
const { list, refresh, forget } = useLocalWishlists()

onMounted(() => refresh())

function adminHref(item: { id: string, editKey: string, adminPath: string }) {
  return `${item.adminPath}#key=${encodeURIComponent(item.editKey)}`
}

function formatDate(iso: string) {
  try {
    return new Intl.DateTimeFormat('ru-RU', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    }).format(new Date(iso))
  } catch {
    return iso
  }
}
</script>

<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-semibold text-zinc-50">
        Мои вишлисты
      </h1>
      <p class="mt-2 text-sm text-zinc-400">
        Список хранится только в этом браузере (localStorage). На другом устройстве его не будет.
      </p>
    </div>

    <div
      v-if="list.length === 0"
      class="wl-card px-5 py-10 text-center"
    >
      <UIcon
        name="i-lucide-bookmark-x"
        class="mx-auto h-8 w-8 text-zinc-600"
      />
      <p class="mt-3 text-zinc-300">
        Пока пусто
      </p>
      <p class="mt-1 text-sm text-zinc-500">
        Создайте вишлист — ссылка сохранится здесь автоматически.
      </p>
      <UButton
        to="/"
        class="mt-5"
        color="primary"
        icon="i-lucide-plus"
        label="Создать"
      />
    </div>

    <ul
      v-else
      class="space-y-3"
    >
      <li
        v-for="item in list"
        :key="item.id"
        class="wl-card wl-card-hover p-4"
      >
        <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div class="min-w-0">
            <p class="truncate text-base font-semibold text-zinc-100">
              {{ item.title }}
            </p>
            <p class="mt-1 text-xs text-zinc-500">
              {{ formatDate(item.createdAt) }} · {{ item.id }}
            </p>
          </div>
          <div class="flex flex-wrap gap-2">
            <UButton
              :to="item.publicPath"
              size="sm"
              color="neutral"
              variant="outline"
              icon="i-lucide-eye"
              label="Публичный"
            />
            <UButton
              :to="adminHref(item)"
              size="sm"
              color="primary"
              variant="soft"
              icon="i-lucide-pencil"
              label="Редактор"
            />
            <UButton
              size="sm"
              color="neutral"
              variant="ghost"
              icon="i-lucide-trash-2"
              aria-label="Убрать из списка"
              @click="forget(item.id)"
            />
          </div>
        </div>
      </li>
    </ul>
  </div>
</template>
