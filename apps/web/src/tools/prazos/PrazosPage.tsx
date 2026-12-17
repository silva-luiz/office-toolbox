import { useState, type FormEvent } from 'react'

import { ApiError, apiSend } from '../../api/client'
import { formatDate, todayIso, weekdayName } from '../../lib/dates'
import { UfOptions } from '../../components/UfOptions'

type Mode = 'business' | 'calendar'
type Result = { end_date: string; skipped: Array<{ date: string; reason: string }> }

const LOCATION_KEY = 'prazos:location'

function savedLocation(): { uf: string; city: string } {
  try {
    const saved = JSON.parse(localStorage.getItem(LOCATION_KEY) ?? '{}') as Record<string, unknown>
    return {
      uf: typeof saved.uf === 'string' ? saved.uf : '',
      city: typeof saved.city === 'string' ? saved.city : '',
    }
  } catch {
    return { uf: '', city: '' }
  }
}

export default function PrazosPage() {
  const [startDate, setStartDate] = useState(todayIso)
  const [days, setDays] = useState('15')
  const [mode, setMode] = useState<Mode>('business')
  const [location, setLocation] = useState(savedLocation)
  const [includeStart, setIncludeStart] = useState(false)
  const [includeOptional, setIncludeOptional] = useState(true)
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const city = location.city.trim()
      const response = await apiSend<Result>('POST', '/api/tools/prazos/calculate', {
        start_date: startDate,
        days: Number(days),
        mode,
        uf: location.uf,
        city: city || null,
        include_start: includeStart,
        include_optional: includeOptional,
      })
      setResult(response)
      localStorage.setItem(LOCATION_KEY, JSON.stringify({ uf: location.uf, city }))
    } catch (caught) {
      setResult(null)
      setError(caught instanceof ApiError ? caught.message : 'Algo deu errado. Tente novamente.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="tool-page">
      <header className="tool-page__header">
        <h1>Calculadora de prazos</h1>
        <p>
          Informe quando o prazo começa e quantos dias ele tem. A calculadora pula fins de semana e
          feriados nacionais, estaduais e os municipais cadastrados pelo administrador.
        </p>
      </header>

      <div className="tool-page__body">
        <form className="form panel" onSubmit={handleSubmit}>
          <div className="form__row">
            <label className="field">
              <span>Data inicial</span>
              <input
                type="date"
                required
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
            </label>
            <label className="field">
              <span>Quantidade de dias</span>
              <input
                type="number"
                required
                min={1}
                max={3650}
                value={days}
                onChange={(e) => setDays(e.target.value)}
              />
            </label>
          </div>

          <fieldset className="field">
            <legend>Tipo de contagem</legend>
            <div className="segmented">
              <label>
                <input
                  type="radio"
                  name="mode"
                  checked={mode === 'business'}
                  onChange={() => setMode('business')}
                />
                <span>Dias úteis</span>
              </label>
              <label>
                <input
                  type="radio"
                  name="mode"
                  checked={mode === 'calendar'}
                  onChange={() => setMode('calendar')}
                />
                <span>Dias corridos</span>
              </label>
            </div>
          </fieldset>

          <div className="form__row">
            <label className="field">
              <span>Estado</span>
              <select
                required
                value={location.uf}
                onChange={(e) => setLocation({ ...location, uf: e.target.value })}
              >
                <UfOptions />
              </select>
            </label>
            <label className="field">
              <span>Cidade (opcional)</span>
              <input
                type="text"
                maxLength={120}
                value={location.city}
                onChange={(e) => setLocation({ ...location, city: e.target.value })}
              />
            </label>
          </div>
          <p className="hint">
            Use o local onde o prazo corre, que pode ser diferente de onde você está.
          </p>

          <label className="check">
            <input
              type="checkbox"
              checked={includeStart}
              onChange={(e) => setIncludeStart(e.target.checked)}
            />
            <span>Contar o dia inicial</span>
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={includeOptional}
              onChange={(e) => setIncludeOptional(e.target.checked)}
            />
            <span>Considerar Carnaval e Corpus Christi como feriados</span>
          </label>

          <button className="button" type="submit" disabled={loading}>
            {loading ? 'Calculando…' : 'Calcular prazo'}
          </button>
        </form>

        <section className="result" aria-live="polite">
          {error && (
            <p role="alert" className="notice notice--error">
              {error}
            </p>
          )}
          {result && (
            <div className="panel result__card">
              <p className="result__label">O prazo termina em</p>
              <p className="result__date">{formatDate(result.end_date)}</p>
              <p className="result__weekday">{weekdayName(result.end_date)}</p>

              <h2>Dias pulados</h2>
              {result.skipped.length === 0 ? (
                <p className="muted">Nenhum dia foi pulado.</p>
              ) : (
                <ul className="skipped">
                  {result.skipped.map((day) => (
                    <li key={day.date}>
                      <span className="skipped__date">{formatDate(day.date)}</span>
                      <span>{day.reason}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
          {!result && !error && (
            <p className="result__empty">O resultado aparece aqui depois do cálculo.</p>
          )}
        </section>
      </div>
    </div>
  )
}
