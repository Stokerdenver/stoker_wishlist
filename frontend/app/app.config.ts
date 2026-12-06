export default defineAppConfig({
  ui: {
    colors: {
      primary: 'blush',
      neutral: 'zinc'
    },
    button: {
      slots: {
        base: 'cursor-pointer'
      }
    },
    card: {
      slots: {
        root: 'bg-zinc-900/80 ring-zinc-800'
      }
    }
  }
})
