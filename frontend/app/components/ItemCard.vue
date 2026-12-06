<script setup lang="ts">
import type { ItemAdmin, ItemPublic } from '~/composables/useApi'
import { formatPrice } from '~/utils/format'

const props = defineProps<{
  item: ItemPublic | ItemAdmin
  mode: 'public' | 'admin'
  canUnreserve?: boolean
  hideReservation?: boolean
}>()

const emit = defineEmits<{
  reserve: []
  unreserve: []
  clear: []
  edit: []
  remove: []
}>()

const price = computed(() => formatPrice(props.item.price_approx, props.item.currency || 'RUB'))

const reserved = computed(() => {
  if (props.hideReservation) return null
  if (props.item.reserved === null || props.item.reserved === undefined) return null
  return props.item.reserved
})
</script>

<template>
  <article class="wl-card wl-card-hover overflow-hidden">
    <div class="flex flex-col sm:flex-row">
      <div class="relative aspect-[16/10] w-full shrink-0 bg-zinc-900 sm:aspect-auto sm:h-auto sm:w-36">
        <img
          v-if="item.image_url"
          :src="item.image_url"
          :alt="item.title"
          class="h-full w-full object-cover"
          loading="lazy"
          referrerpolicy="no-referrer"
        >
        <div
          v-else
          class="flex h-full min-h-28 w-full items-center justify-center text-zinc-700 sm:min-h-full"
        >
          <UIcon
            name="i-lucide-image-off"
            class="h-7 w-7"
          />
        </div>
      </div>

      <div class="flex flex-1 flex-col gap-3 p-4">
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0 space-y-1">
            <h3 class="text-base font-semibold leading-snug text-zinc-100">
              <a
                v-if="item.url"
                :href="item.url"
                target="_blank"
                rel="noopener noreferrer"
                class="hover:text-primary"
              >{{ item.title }}</a>
              <span v-else>{{ item.title }}</span>
            </h3>
            <p
              v-if="price"
              class="text-sm font-medium text-zinc-300"
            >
              ~ {{ price }}
            </p>
            <p
              v-if="item.note"
              class="text-sm leading-relaxed text-zinc-300"
            >
              {{ item.note }}
            </p>
          </div>

          <span
            v-if="reserved === true"
            class="wl-chip wl-chip-reserved shrink-0"
          >Забронировано</span>
          <span
            v-else-if="reserved === false"
            class="wl-chip wl-chip-free shrink-0"
          >Свободно</span>
        </div>

        <p
          v-if="reserved === true && item.reserved_by"
          class="text-sm text-zinc-400"
        >
          Бронь: <span class="text-zinc-200">{{ item.reserved_by }}</span>
        </p>

        <div class="mt-auto flex flex-wrap gap-2 pt-1">
          <template v-if="mode === 'public'">
            <UButton
              v-if="reserved === false"
              color="primary"
              size="md"
              block
              class="sm:w-auto"
              icon="i-lucide-hand"
              label="Забронирую"
              @click="emit('reserve')"
            />
            <UButton
              v-else-if="canUnreserve"
              color="neutral"
              variant="outline"
              size="md"
              icon="i-lucide-undo-2"
              label="Снять бронь"
              @click="emit('unreserve')"
            />
            <UButton
              v-if="item.url"
              :to="item.url"
              target="_blank"
              color="neutral"
              variant="ghost"
              size="md"
              icon="i-lucide-external-link"
              label="Открыть"
            />
          </template>

          <template v-else>
            <UButton
              color="neutral"
              variant="outline"
              size="sm"
              icon="i-lucide-pencil"
              label="Изменить"
              @click="emit('edit')"
            />
            <UButton
              v-if="!hideReservation && reserved === true"
              color="warning"
              variant="soft"
              size="sm"
              icon="i-lucide-eraser"
              label="Сбросить бронь"
              @click="emit('clear')"
            />
            <UButton
              color="error"
              variant="ghost"
              size="sm"
              icon="i-lucide-trash-2"
              label="Удалить"
              @click="emit('remove')"
            />
          </template>
        </div>
      </div>
    </div>
  </article>
</template>
