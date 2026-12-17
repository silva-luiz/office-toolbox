import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { describe, expect, it } from 'vitest'

import { mockFetch } from '../test/fetch'
import { HomePage } from './HomePage'

const TOOLS = [
  {
    slug: 'prazos',
    name: 'Calculadora de prazos',
    description: 'Prazos',
    category: 'Datas',
    icon: 'calendar',
  },
  {
    slug: 'encolhe',
    name: 'Encolhe pra caber',
    description: 'Arquivos',
    category: 'Arquivos',
    icon: 'file',
  },
]

function renderHome(available: string[]) {
  return render(
    <MemoryRouter>
      <HomePage isAvailable={(slug) => available.includes(slug)} />
    </MemoryRouter>,
  )
}

describe('HomePage', () => {
  it('renders tools grouped by category', async () => {
    mockFetch({ body: TOOLS })

    renderHome(['prazos', 'encolhe'])

    expect(await screen.findByRole('heading', { name: 'Datas' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Arquivos' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Calculadora de prazos/ })).toHaveAttribute(
      'href',
      '/ferramentas/prazos',
    )
    expect(screen.getByRole('link', { name: /Encolhe pra caber/ })).toHaveAttribute(
      'href',
      '/ferramentas/encolhe',
    )
  })

  it('does not link tools whose page is not in this build', async () => {
    mockFetch({ body: TOOLS })

    renderHome(['prazos'])

    expect(await screen.findByText('Encolhe pra caber')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /Encolhe pra caber/ })).not.toBeInTheDocument()
  })

  it('shows error message when API fails', async () => {
    mockFetch(new TypeError('Failed to fetch'))

    renderHome([])

    expect(await screen.findByText('Não foi possível carregar as ferramentas.')).toBeInTheDocument()
  })
})
