export type StoredWishlist = {
  id: string
  title: string
  editKey: string
  createdAt: string
  publicPath: string
  adminPath: string
}

const STORAGE_KEY = 'wishlist.mine.v1'
const RESERVE_KEY = 'wishlist.reserves.v1'

function readJson<T>(key: string, fallback: T): T {
  if (!import.meta.client) return fallback
  try {
    const raw = localStorage.getItem(key)
    if (!raw) return fallback
    return JSON.parse(raw) as T
  } catch {
    return fallback
  }
}

function writeJson(key: string, value: unknown) {
  if (!import.meta.client) return
  localStorage.setItem(key, JSON.stringify(value))
}

export function useLocalWishlists() {
  const list = useState<StoredWishlist[]>('mine-wishlists', () => [])

  function refresh() {
    list.value = readJson<StoredWishlist[]>(STORAGE_KEY, [])
  }

  function remember(entry: StoredWishlist) {
    const current = readJson<StoredWishlist[]>(STORAGE_KEY, [])
    const next = [entry, ...current.filter(x => x.id !== entry.id)]
    writeJson(STORAGE_KEY, next)
    list.value = next
  }

  function forget(id: string) {
    const next = readJson<StoredWishlist[]>(STORAGE_KEY, []).filter(x => x.id !== id)
    writeJson(STORAGE_KEY, next)
    list.value = next
  }

  if (import.meta.client && list.value.length === 0) {
    refresh()
  }

  return { list, refresh, remember, forget }
}

export function useReserveTokens() {
  function getToken(itemId: string): string | null {
    const map = readJson<Record<string, string>>(RESERVE_KEY, {})
    return map[itemId] || null
  }

  function setToken(itemId: string, token: string) {
    const map = readJson<Record<string, string>>(RESERVE_KEY, {})
    map[itemId] = token
    writeJson(RESERVE_KEY, map)
  }

  function clearToken(itemId: string) {
    const map = readJson<Record<string, string>>(RESERVE_KEY, {})
    delete map[itemId]
    writeJson(RESERVE_KEY, map)
  }

  return { getToken, setToken, clearToken }
}
