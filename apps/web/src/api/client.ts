/** Thin wrapper around fetch for the toolbox API. */

export type ToolManifest = {
  slug: string
  name: string
  description: string
  category: string
  icon: string
}

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

const GENERIC_INVALID = 'Dados inválidos. Confira os campos.'
const GENERIC_FAILURE = 'Algo deu errado. Tente novamente.'
const NETWORK_FAILURE = 'Não foi possível conectar ao servidor.'

async function errorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    const detail = (body as { detail?: unknown }).detail
    if (typeof detail === 'string') return detail
  } catch {
    // Not JSON: fall through to the generic message.
  }
  return response.status === 422 ? GENERIC_INVALID : GENERIC_FAILURE
}

async function request<T>(path: string, init: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, init)
  } catch {
    throw new ApiError(0, NETWORK_FAILURE)
  }
  if (!response.ok) throw new ApiError(response.status, await errorMessage(response))
  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export function apiGet<T>(path: string, init?: RequestInit): Promise<T> {
  return request<T>(path, { ...init, method: 'GET' })
}

export function apiSend<T>(
  method: 'POST' | 'DELETE',
  path: string,
  body?: unknown,
  headers?: Record<string, string>,
): Promise<T> {
  return request<T>(path, {
    method,
    headers: { ...(body === undefined ? {} : { 'Content-Type': 'application/json' }), ...headers },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
}
