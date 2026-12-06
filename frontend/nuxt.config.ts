// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  modules: [
    '@nuxt/ui'
  ],

  devtools: {
    enabled: false
  },

  css: ['~/assets/css/main.css'],

  // Icons used in the UI are bundled here. /api is proxied to FastAPI, so
  // they must not be loaded from the icon endpoint under /api.
  icon: {
    clientBundle: {
      scan: true
    }
  },

  colorMode: {
    preference: 'dark',
    fallback: 'dark'
  },

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || ''
    }
  },

  nitro: {
    devProxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  },

  routeRules: {
    '/api/**': { proxy: 'http://127.0.0.1:8000/api/**' }
  },

  compatibilityDate: '2026-06-30',

  app: {
    head: {
      htmlAttrs: { lang: 'ru' },
      title: 'Вишлист',
      meta: [
        { name: 'viewport', content: 'width=device-width, initial-scale=1, viewport-fit=cover' },
        { name: 'theme-color', content: '#0c0d10' },
        { name: 'description', content: 'Вишлисты без регистрации — по секретным ссылкам' }
      ]
    }
  }
})
