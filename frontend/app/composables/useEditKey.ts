/** Read edit key from URL hash (#key=...) and keep it out of query strings. */
export function useEditKeyFromHash() {
  const editKey = useState<string>('edit-key', () => '')

  function parseHash(): string {
    if (!import.meta.client) return ''
    const hash = window.location.hash.replace(/^#/, '')
    const params = new URLSearchParams(hash)
    return params.get('key') || ''
  }

  function syncFromHash() {
    editKey.value = parseHash()
  }

  function setHashKey(key: string) {
    if (!import.meta.client) return
    const params = new URLSearchParams(window.location.hash.replace(/^#/, ''))
    params.set('key', key)
    const next = `#${params.toString()}`
    if (window.location.hash !== next) {
      history.replaceState(null, '', `${window.location.pathname}${window.location.search}${next}`)
    }
    editKey.value = key
  }

  onMounted(() => {
    syncFromHash()
    window.addEventListener('hashchange', syncFromHash)
  })

  onBeforeUnmount(() => {
    if (import.meta.client) {
      window.removeEventListener('hashchange', syncFromHash)
    }
  })

  return { editKey, syncFromHash, setHashKey }
}
