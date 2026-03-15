import { ApiClientError, type ApiErrorResponse, type ApiSuccess } from './types'
import { emitApiRequestEvent } from './events'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'

function buildUrl(path: string): string {
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }

  if (path.startsWith('/')) {
    return `${API_BASE_URL}${path}`
  }

  return `${API_BASE_URL}/${path}`
}

function isApiErrorResponse(payload: unknown): payload is ApiErrorResponse {
  return Boolean(
    payload &&
      typeof payload === 'object' &&
      'error' in payload &&
      typeof (payload as { error?: unknown }).error === 'object',
  )
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const method = init?.method?.toUpperCase() ?? 'GET'
  const headers = new Headers(init?.headers ?? {})
  const isFormDataBody = init?.body instanceof FormData
  if (!isFormDataBody && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  const response = await fetch(buildUrl(path), {
    ...init,
    headers,
  })

  const payload = (await response.json().catch(() => ({}))) as unknown

  if (!response.ok) {
    if (method !== 'GET') {
      emitApiRequestEvent({
        method,
        path,
        status: response.status,
        ok: false,
        message: `Request failed (${response.status})`,
      })
    }

    if (isApiErrorResponse(payload)) {
      throw new ApiClientError({
        code: payload.error.code,
        message: payload.error.message,
        status: response.status,
        details: payload.error.details,
      })
    }

    throw new ApiClientError({
      code: 'request_failed',
      message: 'Request failed',
      status: response.status,
      details: payload,
    })
  }

  if (method !== 'GET') {
    emitApiRequestEvent({
      method,
      path,
      status: response.status,
      ok: true,
      message: 'Request completed',
    })
  }

  const success = payload as ApiSuccess<T>
  return success.data
}
