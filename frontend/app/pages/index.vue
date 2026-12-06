<script setup lang="ts">
const api = useApi()
const { remember } = useLocalWishlists()
const toast = useToast()

const title = ref('')
const hideReservations = ref(true)
const loading = ref(false)
const created = ref<{
  id: string
  title: string
  edit_key: string
  publicUrl: string
  adminUrl: string
} | null>(null)

const origin = computed(() => {
  if (import.meta.client) return window.location.origin
  return ''
})

async function createWishlist() {
  const trimmed = title.value.trim()
  if (!trimmed) {
    toast.add({ title: 'Введите название', color: 'warning' })
    return
  }
  loading.value = true
  try {
    const data = await api.createWishlist(trimmed, hideReservations.value)
    const publicUrl = `${origin.value}${data.public_path}`
    const adminUrl = `${origin.value}${data.admin_path}#key=${encodeURIComponent(data.edit_key)}`
    created.value = {
      id: data.id,
      title: data.title,
      edit_key: data.edit_key,
      publicUrl,
      adminUrl
    }
    remember({
      id: data.id,
      title: data.title,
      editKey: data.edit_key,
      createdAt: new Date().toISOString(),
      publicPath: data.public_path,
      adminPath: data.admin_path
    })
  } catch (e) {
    toast.add({
      title: 'Не удалось создать',
      description: e instanceof Error ? e.message : String(e),
      color: 'error'
    })
  } finally {
    loading.value = false
  }
}

function reset() {
  created.value = null
  title.value = ''
  hideReservations.value = true
}
</script>

<template>
  <div class="space-y-8">
    <section class="space-y-3">
      <p class="text-sm font-medium text-primary">
        Без регистрации
      </p>
      <h1 class="text-3xl font-semibold tracking-tight text-zinc-50 sm:text-4xl">
        Вишлист для друзей
      </h1>
      <p class="max-w-xl text-base leading-relaxed text-zinc-400">
        Создайте список желаний со ссылками и ценами. Друзья откроют публичную ссылку
        и забронируют подарок — вы получите сюрприз.
      </p>
    </section>

    <section
      v-if="!created"
      class="wl-card p-5 sm:p-7"
    >
      <form
        class="space-y-5"
        @submit.prevent="createWishlist"
      >
        <UFormField
          label="Название"
          hint="Например: ДР Ромы, 2027"
        >
          <UInput
            v-model="title"
            size="xl"
            placeholder="Мой день рождения"
            autofocus
            class="w-full"
          />
        </UFormField>

        <div class="flex items-start gap-3 rounded-xl border border-white/6 bg-zinc-950/40 p-3">
          <USwitch
            v-model="hideReservations"
            class="mt-0.5"
          />
          <div>
            <p class="text-sm font-medium text-zinc-200">
              Скрывать от меня брони
            </p>
            <p class="mt-1 text-sm leading-relaxed text-zinc-300">
              На админ-странице не будут видны статусы и имена — сюрприз сохранится.
              Публичная страница покажет всё как обычно.
            </p>
            <p class="mt-1 text-sm leading-relaxed text-zinc-300">
              Это необязательно: скрытие просто включено по умолчанию.
            </p>
          </div>
        </div>

        <UButton
          type="submit"
          size="xl"
          block
          color="primary"
          :loading="loading"
          icon="i-lucide-sparkles"
          label="Создать вишлист"
        />
      </form>
    </section>

    <section
      v-else
      class="space-y-4"
    >
      <div class="wl-card space-y-4 p-5 sm:p-7">
        <div class="flex items-start gap-3">
          <span class="mt-0.5 inline-flex h-9 w-9 items-center justify-center rounded-full bg-emerald-400/15 text-emerald-300">
            <UIcon
              name="i-lucide-check"
              class="h-5 w-5"
            />
          </span>
          <div>
            <h2 class="text-xl font-semibold text-zinc-50">
              «{{ created.title }}» готов
            </h2>
            <p class="mt-1 text-sm leading-relaxed text-zinc-300">
              Публичную ссылку можно отправить друзьям. Админскую — только себе.
            </p>
          </div>
        </div>

        <LinkCopyRow
          label="Публичная ссылка"
          :value="created.publicUrl"
          hint="Её можно отправить друзьям"
          tone="public"
        />
        <LinkCopyRow
          label="Админ-ссылка"
          :value="created.adminUrl"
          hint="Только для вас: добавление и редактирование подарков"
          tone="admin"
        >
          <template #alert>
            <div class="mb-3 space-y-2">
              <p class="inline-flex items-center gap-1.5 rounded-md bg-primary px-2 py-1 text-xs font-bold tracking-wide text-inverted">
                <UIcon
                  name="i-lucide-triangle-alert"
                  class="size-3.5 shrink-0"
                />
                ВНИМАНИЕ!
              </p>
              <p class="text-sm leading-relaxed text-zinc-100">
                Сохраните админ-ссылку сейчас. Если потеряете её, восстановить нельзя.
                Не публикуйте её и не отправляйте в общий чат.
              </p>
            </div>
          </template>
        </LinkCopyRow>

        <div class="flex flex-col gap-2 sm:flex-row">
          <UButton
            :to="`/w/${created.id}/edit#key=${encodeURIComponent(created.edit_key)}`"
            color="primary"
            size="lg"
            block
            icon="i-lucide-pencil-line"
            label="Открыть редактор"
          />
          <UButton
            :to="`/w/${created.id}`"
            color="neutral"
            variant="outline"
            size="lg"
            block
            icon="i-lucide-eye"
            label="Публичный вид"
          />
        </div>
      </div>

      <UButton
        color="neutral"
        variant="ghost"
        icon="i-lucide-plus"
        label="Создать ещё один"
        @click="reset"
      />
    </section>
  </div>
</template>
