import { Suspense } from 'react'
import { Link, useParams } from 'react-router'

import { toolPages, type ToolPages } from '../tools/registry'

export function ToolRoute({ pages = toolPages }: { pages?: ToolPages }) {
  const { slug = '' } = useParams()
  const Page = Object.hasOwn(pages, slug) ? pages[slug] : undefined

  if (!Page) {
    return (
      <section className="panel">
        <h1>Ferramenta não encontrada</h1>
        <p>O endereço pode estar errado, ou a ferramenta não está instalada aqui.</p>
        <Link to="/">Voltar para o início</Link>
      </section>
    )
  }

  return (
    <Suspense fallback={<p className="muted">Carregando…</p>}>
      <Page />
    </Suspense>
  )
}
