import { describe, expect, it } from 'vitest'

import { mockFetch } from '../test/fetch'
import { ApiError, apiGet, apiSend } from './client'

describe('api client', () => {
  it('returns parsed JSON on success', async () => {
    mockFetch({ body: { status: 'ok' } })

    await expect(apiGet('/api/health')).resolves.toEqual({ status: 'ok' })
  })

  it('throws ApiError with the server detail string', async () => {
    mockFetch({ status: 422, body: { detail: 'Data inválida: 31/04' } })

    const error = await apiSend('POST', '/api/x', {}).catch((e: unknown) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ status: 422, message: 'Data inválida: 31/04' })
  })

  it('uses a generic Portuguese message when detail is a validation list', async () => {
    mockFetch({ status: 422, body: { detail: [{ msg: 'Input should be >= 1' }] } })

    await expect(apiSend('POST', '/api/x', {})).rejects.toMatchObject({
      status: 422,
      message: 'Dados inválidos. Confira os campos.',
    })
  })

  it('sends JSON body and extra headers, and returns undefined on 204', async () => {
    const fetchMock = mockFetch({ status: 204 })

    await expect(
      apiSend('DELETE', '/api/x/1', undefined, { 'X-Admin-Token': 't' }),
    ).resolves.toBeUndefined()
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/x/1',
      expect.objectContaining({
        method: 'DELETE',
        headers: expect.objectContaining({ 'X-Admin-Token': 't' }),
      }),
    )
  })
})
