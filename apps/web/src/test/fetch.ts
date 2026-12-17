import { vi } from 'vitest'

/** Replace the global fetch with one that answers each call with the given responses, in order. */
export function mockFetch(...responses: Array<{ status?: number; body?: unknown } | Error>) {
  const fetchMock = vi.fn()
  for (const response of responses) {
    if (response instanceof Error) {
      fetchMock.mockRejectedValueOnce(response)
    } else {
      fetchMock.mockResolvedValueOnce(
        new Response(response.body === undefined ? null : JSON.stringify(response.body), {
          status: response.status ?? 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
    }
  }
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}
