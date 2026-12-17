import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router'
import { describe, expect, it } from 'vitest'

import { ToolRoute } from './ToolRoute'

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route
          path="/ferramentas/:slug"
          element={<ToolRoute pages={{ demo: () => <p>Página demo</p> }} />}
        />
      </Routes>
    </MemoryRouter>,
  )
}

describe('ToolRoute', () => {
  it('renders the page of a known tool', async () => {
    renderAt('/ferramentas/demo')

    expect(await screen.findByText('Página demo')).toBeInTheDocument()
  })

  it('shows not found for an unknown tool', () => {
    renderAt('/ferramentas/nao-existe')

    expect(screen.getByRole('heading', { name: 'Ferramenta não encontrada' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Voltar para o início' })).toHaveAttribute('href', '/')
  })
})
