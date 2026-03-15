import { useEffect, useState } from 'react'

import { API_REQUEST_EVENT, type ApiRequestEventDetail } from '@/lib/api/events'

type ToastItem = {
  id: number
  detail: ApiRequestEventDetail
}

export function RequestToastCenter() {
  const [items, setItems] = useState<ToastItem[]>([])

  useEffect(() => {
    const onApiEvent = (event: Event) => {
      const customEvent = event as CustomEvent<ApiRequestEventDetail>
      const next: ToastItem = {
        id: Date.now() + Math.floor(Math.random() * 1000),
        detail: customEvent.detail,
      }
      setItems((prev) => [...prev, next])
      window.setTimeout(() => {
        setItems((prev) => prev.filter((item) => item.id !== next.id))
      }, 3000)
    }

    window.addEventListener(API_REQUEST_EVENT, onApiEvent)
    return () => window.removeEventListener(API_REQUEST_EVENT, onApiEvent)
  }, [])

  if (!items.length) return null

  return (
    <div className="pointer-events-none fixed right-4 top-4 z-50 flex w-80 flex-col gap-2">
      {items.map((item) => (
        <div
          key={item.id}
          className={
            item.detail.ok
              ? 'rounded-md border border-border bg-card p-3 text-sm shadow'
              : 'rounded-md border border-destructive/40 bg-card p-3 text-sm shadow'
          }
        >
          <p className="font-medium">{item.detail.ok ? 'Request success' : 'Request failed'}</p>
          <p className="text-xs text-muted-foreground">
            {item.detail.method} {item.detail.path}
          </p>
          <p className="text-xs text-muted-foreground">Status: {item.detail.status}</p>
        </div>
      ))}
    </div>
  )
}
