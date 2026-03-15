export const API_REQUEST_EVENT = 'app:api-request'

export type ApiRequestEventDetail = {
  method: string
  path: string
  status: number
  ok: boolean
  message: string
}

export function emitApiRequestEvent(detail: ApiRequestEventDetail) {
  if (typeof window === 'undefined') return
  window.dispatchEvent(
    new CustomEvent<ApiRequestEventDetail>(API_REQUEST_EVENT, {
      detail,
    }),
  )
}
