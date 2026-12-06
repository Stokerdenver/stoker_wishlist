<script setup lang="ts">
useHead({
  htmlAttrs: { lang: 'ru' },
  link: [
    { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
    { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
    {
      rel: 'stylesheet',
      href: 'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap'
    }
  ]
})

useSeoMeta({
  title: 'Вишлист',
  description: 'Создавайте вишлисты без регистрации. Друзья бронируют подарки по ссылке.'
})
</script>

<template>
  <UApp>
    <div class="wl-shell">
      <header class="sticky top-0 z-40 border-b border-white/5 bg-[#0c0d10]/80 backdrop-blur-md">
        <div class="mx-auto flex h-14 max-w-3xl items-center justify-between px-4 sm:px-6">
          <NuxtLink
            to="/"
            class="flex items-center gap-2 rounded-md text-sm font-semibold tracking-tight text-zinc-100"
          >
            <span class="inline-flex size-7 items-center justify-center rounded-lg bg-primary text-inverted ring-1 ring-black/25">
              <UIcon
                name="i-lucide-gift"
                class="size-4"
              />
            </span>
            Вишлист
          </NuxtLink>
          <nav class="flex items-center gap-1">
            <UButton
              to="/mine"
              color="neutral"
              variant="ghost"
              size="sm"
              icon="i-lucide-bookmark"
              label="Мои"
              class="hidden sm:inline-flex"
            />
            <UButton
              to="/mine"
              color="neutral"
              variant="ghost"
              size="sm"
              icon="i-lucide-bookmark"
              class="sm:hidden"
              aria-label="Мои вишлисты"
            />
            <UButton
              to="/"
              color="primary"
              variant="soft"
              size="sm"
              icon="i-lucide-plus"
              label="Создать"
              class="hidden sm:inline-flex"
            />
          </nav>
        </div>
      </header>

      <main class="mx-auto w-full max-w-3xl px-4 py-6 pb-12 sm:px-6 sm:py-10 sm:pb-16">
        <NuxtPage />
      </main>
    </div>
  </UApp>
</template>
