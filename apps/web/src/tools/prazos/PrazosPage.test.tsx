import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it } from 'vitest'

import { mockFetch } from '../../test/fetch'
import PrazosPage from './PrazosPage'

async function fillAndSubmit(options: { city?: string } = {}) {
  const user = userEvent.setup()
  fireEvent.change(screen.getByLabelText('Data inicial'), { target: { value: '2026-07-08' } })
  await user.clear(screen.getByLabelText('Quantidade de dias'))
  await user.type(screen.getByLabelText('Quantidade de dias'), '1')
  await user.selectOptions(screen.getByLabelText('Estado'), 'SP')
  if (options.city) await user.type(screen.getByLabelText(/Cidade/), options.city)
  await user.click(screen.getByRole('button', { name: 'Calcular prazo' }))
}

describe('PrazosPage', () => {
  afterEach(() => localStorage.clear())

  it('submits form and shows result', async () => {
    const fetchMock = mockFetch({
      body: {
        end_date: '2026-07-10',
        skipped: [{ date: '2026-07-09', reason: 'Revolução Constitucionalista' }],
      },
    })
    render(<PrazosPage />)

    await fillAndSubmit()

    expect(await screen.findByText('10/07/2026')).toBeInTheDocument()
    expect(screen.getByText('sexta-feira')).toBeInTheDocument()
    expect(screen.getByText('Revolução Constitucionalista')).toBeInTheDocument()
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit]
    expect(url).toBe('/api/tools/prazos/calculate')
    expect(JSON.parse(init.body as string)).toEqual({
      start_date: '2026-07-08',
      days: 1,
      mode: 'business',
      uf: 'SP',
      city: null,
      include_start: false,
      include_optional: true,
    })
  })

  it('says when no day was skipped', async () => {
    mockFetch({ body: { end_date: '2026-07-09', skipped: [] } })
    render(<PrazosPage />)

    await fillAndSubmit()

    expect(await screen.findByText('Nenhum dia foi pulado.')).toBeInTheDocument()
  })

  it('shows server validation message', async () => {
    mockFetch({ status: 422, body: { detail: 'UF inválida' } })
    render(<PrazosPage />)

    await fillAndSubmit()

    expect(await screen.findByRole('alert')).toHaveTextContent('UF inválida')
  })

  it('remembers the last state and city used', async () => {
    mockFetch({ body: { end_date: '2026-07-10', skipped: [] } })
    const { unmount } = render(<PrazosPage />)
    await fillAndSubmit({ city: 'Campinas' })
    await screen.findByText('10/07/2026')
    unmount()

    render(<PrazosPage />)

    expect(screen.getByLabelText('Estado')).toHaveValue('SP')
    expect(screen.getByLabelText(/Cidade/)).toHaveValue('Campinas')
  })
})
