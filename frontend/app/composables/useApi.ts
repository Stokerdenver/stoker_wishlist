export type WishlistCreated = {
  id: string
  title: string
  edit_key: string
  hide_reservations: boolean
  public_path: string
  admin_path: string
}

export type ItemPublic = {
  id: string
  title: string
  url: string | null
  price_approx: number | null
  currency: string
  note: string | null
  image_url: string | null
  reserved: boolean
  reserved_by: string | null
}

export type ItemAdmin = {
  id: string
  title: string
  url: string | null
  price_approx: number | null
  currency: string
  note: string | null
  image_url: string | null
  reserved: boolean | null
  reserved_by: string | null
  reserved_at: string | null
}

export type WishlistPublic = {
  id: string
  title: string
  items: ItemPublic[]
}

export type WishlistAdmin = {
  id: string
  title: string
  hide_reservations: boolean
  items: ItemAdmin[]
}

export type OgResult = {
  ok: boolean
  url: string
  title?: string | null
  image?: string | null
  description?: string | null
  error?: string | null
}

function apiBase() {
  const config = useRuntimeConfig()
  return (config.public.apiBase as string) || ''
}

async function api<T>(
  path: string,
  options: {
    method?: string
    body?: unknown
    headers?: Record<string, string>
  } = {}
): Promise<T> {
  const headers: Record<string, string> = {
    Accept: 'application/json',
    ...(options.headers || {})
  }
  if (options.body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  const res = await fetch(`${apiBase()}${path}`, {
    method: options.method || 'GET',
    headers,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined
  })

  let data: unknown = null
  const text = await res.text()
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = { detail: text }
    }
  }

  if (!res.ok) {
    const detail =
      data && typeof data === 'object' && data !== null && 'detail' in data
        ? String((data as { detail: unknown }).detail)
        : `Ошибка ${res.status}`
    const err = new Error(detail) as Error & { status: number }
    err.status = res.status
    throw err
  }

  return data as T
}

export function useApi() {
  return {
    createWishlist(title: string, hideReservations: boolean) {
      return api<WishlistCreated>('/api/wishlists', {
        method: 'POST',
        body: { title, hide_reservations: hideReservations }
      })
    },
    getPublic(id: string) {
      return api<WishlistPublic>(`/api/wishlists/${id}`)
    },
    getAdmin(id: string, editKey: string) {
      return api<WishlistAdmin>(`/api/wishlists/${id}/admin`, {
        headers: { 'X-Edit-Key': editKey }
      })
    },
    addItem(id: string, editKey: string, payload: Record<string, unknown>) {
      return api<ItemAdmin>(`/api/wishlists/${id}/items`, {
        method: 'POST',
        headers: { 'X-Edit-Key': editKey },
        body: payload
      })
    },
    updateItem(id: string, itemId: string, editKey: string, payload: Record<string, unknown>) {
      return api<ItemAdmin>(`/api/wishlists/${id}/items/${itemId}`, {
        method: 'PATCH',
        headers: { 'X-Edit-Key': editKey },
        body: payload
      })
    },
    deleteItem(id: string, itemId: string, editKey: string) {
      return api<{ detail: string }>(`/api/wishlists/${id}/items/${itemId}`, {
        method: 'DELETE',
        headers: { 'X-Edit-Key': editKey }
      })
    },
    reserve(itemId: string, name: string) {
      return api<{ reserve_token: string, reserved_by: string }>(`/api/items/${itemId}/reserve`, {
        method: 'POST',
        body: { name }
      })
    },
    unreserve(itemId: string, opts: { reserveToken?: string, editKey?: string }) {
      const headers: Record<string, string> = {}
      if (opts.reserveToken) headers['X-Reserve-Token'] = opts.reserveToken
      if (opts.editKey) headers['X-Edit-Key'] = opts.editKey
      return api<{ detail: string }>(`/api/items/${itemId}/reserve`, {
        method: 'DELETE',
        headers
      })
    },
    fetchOg(url: string) {
      return api<OgResult>('/api/og', {
        method: 'POST',
        body: { url }
      })
    }
  }
}
