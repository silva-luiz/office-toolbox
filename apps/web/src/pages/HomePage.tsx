import { useEffect, useState } from 'react'
import { Link } from 'react-router'

import { apiGet, type ToolManifest } from '../api/client'
import { toolPages } from '../tools/registry'

type State =
  { status: 'loading' } | { status: 'error' } | { status: 'ready'; tools: ToolManifest[] }

function groupByCategory(tools: ToolManifest[]): Map<string, ToolManifest[]> {
  const groups = new Map<string, ToolManifest[]>()
  for (const tool of tools) {
    groups.set(tool.category, [...(groups.get(tool.category) ?? []), tool])
  }
  return groups
}

const isInBuild = (slug: string) => Object.hasOwn(toolPages, slug)

export function HomePage({ isAvailable = isInBuild }: { isAvailable?: (slug: string) => boolean }) {
  const [state, setState] = useState<State>({ status: 'loading' })

  useEffect(() => {
    const controller = new AbortController()
    apiGet<ToolManifest[]>('/api/tools', { signal: controller.signal })
      .then((tools) => setState({ status: 'ready', tools }))
      .catch(() => {
        if (!controller.signal.aborted) setState({ status: 'error' })
      })
    return () => controller.abort()
  }, [])

  return (
    <section>
      <h1>Ferramentas</h1>
      <p className="lead">
        Ferramentas simples para o dia a dia do escritório. Tudo roda no servidor da sua empresa.
      </p>

      {state.status === 'loading' && <p className="muted">Carregando…</p>}
      {state.status === 'error' && (
        <p role="alert" className="error">
          Não foi possível carregar as ferramentas.
        </p>
      )}
      {state.status === 'ready' &&
        [...groupByCategory(state.tools)].map(([category, tools]) => (
          <section key={category} className="category">
            <h2>{category}</h2>
            <ul className="tool-grid">
              {tools.map((tool) => (
                <li key={tool.slug}>
                  {isAvailable(tool.slug) ? (
                    <Link className="tool-card" to={`/ferramentas/${tool.slug}`}>
                      <strong>{tool.name}</strong>
                      <span>{tool.description}</span>
                    </Link>
                  ) : (
                    <div className="tool-card tool-card--soon">
                      <strong>{tool.name}</strong>
                      <span>{tool.description}</span>
                      <em>Em breve</em>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          </section>
        ))}
    </section>
  )
}
