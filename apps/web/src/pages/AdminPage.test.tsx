import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it } from 'vitest'

import { mockFetch } from '../test/fetch'
import { AdminPage } from './AdminPage'

const HOLIDAY = {
  id: 7,
  scope: 'city',
  uf: 'SP',
  city: 'campinas',
  month: 12,
  day: 8,
  year: null,
  name: 'Nossa Senhora da Conceição',
}

describe('AdminPage', () => {
  afterEach(() => sessionStorage.clear())

  it('asks for the token first and keeps it for the session', async () => {
    const user = userEvent.setup()
    render(<AdminPage />)

    await user.type(screen.getByLabelText('Token de administração'), 'abc')
    await user.click(screen.getByRole('button', { name: 'Entrar' }))

    expect(sessionStorage.getItem('adminToken')).toBe('abc')
    expect(screen.getByRole('button', { name: 'Ver feriados' })).toBeInTheDocument()
  })

  it('asks for the token again on 401', async () => {
    sessionStorage.setItem('adminToken', 'wrong')
    mockFetch({ status: 401, body: { detail: 'Token de admin inválido' } })
    const user = userEvent.setup()
    render(<AdminPage />)

    await user.selectOptions(screen.getByLabelText('Estado'), 'SP')
    await user.click(screen.getByRole('button', { name: 'Ver feriados' }))

    expect(await screen.findByText('Token inválido. Digite o token novamente.')).toBeInTheDocument()
    expect(screen.getByLabelText('Token de administração')).toBeInTheDocument()
    expect(sessionStorage.getItem('adminToken')).toBeNull()
  })

  it('adds a holiday and refreshes the list', async () => {
    sessionStorage.setItem('adminToken', 'abc')
    const fetchMock = mockFetch({ body: [] }, { status: 201, body: HOLIDAY }, { body: [HOLIDAY] })
    const user = userEvent.setup()
    render(<AdminPage />)

    await user.selectOptions(screen.getByLabelText('Estado'), 'SP')
    await user.type(screen.getByLabelText('Cidade'), 'Campinas')
    await user.click(screen.getByRole('button', { name: 'Ver feriados' }))
    expect(
      await screen.findByText('Nenhum feriado cadastrado para este local.'),
    ).toBeInTheDocument()

    await user.type(screen.getByLabelText('Dia'), '8')
    await user.selectOptions(screen.getByLabelText('Mês'), '12')
    await user.type(screen.getByLabelText('Nome do feriado'), 'Nossa Senhora da Conceição')
    await user.click(screen.getByRole('button', { name: 'Adicionar feriado' }))

    expect(
      await screen.findByRole('cell', { name: 'Nossa Senhora da Conceição' }),
    ).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Excluir Nossa Senhora da Conceição' }),
    ).toBeInTheDocument()
    const [url, init] = fetchMock.mock.calls[1] as [string, RequestInit]
    expect(url).toBe('/api/admin/prazos/holidays')
    expect(init.headers).toMatchObject({ 'X-Admin-Token': 'abc' })
    expect(JSON.parse(init.body as string)).toEqual({
      uf: 'SP',
      city: 'Campinas',
      day: 8,
      month: 12,
      year: null,
      name: 'Nossa Senhora da Conceição',
    })
  })

  it('explains when the admin area is disabled', async () => {
    sessionStorage.setItem('adminToken', 'abc')
    mockFetch({ status: 503, body: { detail: 'Admin desativado' } })
    const user = userEvent.setup()
    render(<AdminPage />)

    await user.selectOptions(screen.getByLabelText('Estado'), 'SP')
    await user.click(screen.getByRole('button', { name: 'Ver feriados' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/desativada nesta instalação/)
  })
})
