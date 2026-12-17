import { useEffect, useState } from 'react'
import { Link } from 'react-router'

import { apiGet, type ToolManifest } from '../api/client'
import { ToolIcon } from '../components/ToolIcon'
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
    <>
      <section className="intro">
        <h1>Ferramentas para o dia a dia do escritório</h1>
        <p>
          O Office Toolbox reúne pequenas ferramentas para tarefas que tomam tempo na rotina:
          calcular a data final de um prazo considerando feriados, deixar um arquivo no tamanho
          certo para enviar e outras que vão chegando. Não precisa instalar nada nem criar conta:
          escolha uma ferramenta abaixo e use direto pelo navegador.
        </p>
        <p>
          Ele roda no servidor da sua empresa, então os arquivos e dados que você usa aqui não
          passam por serviços de terceiros.
        </p>
      </section>

      <section className="tools" aria-labelledby="tools-title">
        <h2 id="tools-title">Ferramentas disponíveis</h2>

        {state.status === 'loading' && <p className="muted">Carregando ferramentas…</p>}
        {state.status === 'error' && (
          <p role="alert" className="error">
            Não foi possível carregar as ferramentas.
          </p>
        )}
        {state.status === 'ready' &&
          [...groupByCategory(state.tools)].map(([category, tools]) => (
            <section key={category} className="category">
              <h3>{category}</h3>
              <ul className="tool-grid">
                {tools.map((tool) => (
                  <li key={tool.slug}>
                    {isAvailable(tool.slug) ? (
                      <Link className="tool-card" to={`/ferramentas/${tool.slug}`}>
                        <ToolCardBody tool={tool} footer="Abrir ferramenta" />
                      </Link>
                    ) : (
                      <div className="tool-card tool-card--soon">
                        <ToolCardBody tool={tool} footer="Em breve" />
                      </div>
                    )}
                  </li>
                ))}
              </ul>
            </section>
          ))}
      </section>
    </>
  )
}

function ToolCardBody({ tool, footer }: { tool: ToolManifest; footer: string }) {
  return (
    <>
      <span className="tool-card__icon">
        <ToolIcon name={tool.icon} />
      </span>
      <strong className="tool-card__name">{tool.name}</strong>
      <span className="tool-card__description">{tool.description}</span>
      <span className="tool-card__footer">{footer}</span>
    </>
  )
}
