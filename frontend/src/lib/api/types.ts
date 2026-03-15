export type ApiErrorPayload = {
  code: string
  message: string
  details?: unknown
}

export type ApiSuccess<T> = {
  data: T
}

export type ApiErrorResponse = {
  error: ApiErrorPayload
}

export class ApiClientError extends Error {
  code: string
  status: number
  details?: unknown

  constructor(params: { code: string; message: string; status: number; details?: unknown }) {
    super(params.message)
    this.name = 'ApiClientError'
    this.code = params.code
    this.status = params.status
    this.details = params.details
  }
}
