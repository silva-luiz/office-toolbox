import { useState, type FormEvent } from 'react'

import { ApiError, apiGet, apiSend } from '../api/client'
import { UfOptions } from '../components/UfOptions'

type Holiday = {
  id: number
  scope: 'state' | 'city'
  uf: string
  city: string | null
  month: number
  day: number
  year: number | null
  name: string
}

const TOKEN_KEY = 'adminToken'
const MONTHS = [
  'janeiro',
  'fevereiro',
  'março',
  'abril',
  'maio',
  'junho',
  'julho',
  'agosto',
  'setembro',
  'outubro',
  'novembro',
  'dezembro',
]

const pad = (n: number) => String(n).padStart(2, '0')
const titleCase = (text: string) => text.replace(/(^|\s)\p{L}/gu, (s) => s.toUpperCase())

function holidayDate(h: Holiday): string {
  return `${pad(h.day)}/${pad(h.month)}${h.year ? `/${h.year}` : ''}`
}

export function AdminPage() {
  const [token, setToken] = useState(() => sessionStorage.getItem(TOKEN_KEY) ?? '')
  const [tokenInput, setTokenInput] = useState('')
  const [notice, setNotice] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [uf, setUf] = useState('')
  const [city, setCity] = useState('')
  const [holidays, setHolidays] = useState<Holiday[] | null>(null)
  const [newDay, setNewDay] = useState('')
  const [newMonth, setNewMonth] = useState('1')
  const [newYear, setNewYear] = useState('')
  const [newName, setNewName] = useState('')

  const headers = { 'X-Admin-Token': token }

  function handleFailure(caught: unknown) {
    if (caught instanceof ApiError && caught.status === 401) {
      sessionStorage.removeItem(TOKEN_KEY)
      setToken('')
      setNotice('Token inválido. Digite o token novamente.')
      return
    }
    if (caught instanceof ApiError && caught.status === 503) {
      setError(
        'A área de administração está desativada nesta instalação. Para ativá-la, defina ADMIN_TOKEN no servidor.',
      )
      return
    }
    setError(caught instanceof ApiError ? caught.message : 'Algo deu errado. Tente novamente.')
  }

  async function loadHolidays() {
    setError(null)
    const query = new URLSearchParams({ uf })
    if (city.trim()) query.set('city', city.trim())
    try {
      setHolidays(await apiGet<Holiday[]>(`/api/admin/prazos/holidays?${query}`, { headers }))
    } catch (caught) {
      handleFailure(caught)
    }
  }

  function signIn(event: FormEvent) {
    event.preventDefault()
    sessionStorage.setItem(TOKEN_KEY, tokenInput)
    setToken(tokenInput)
    setTokenInput('')
    setNotice(null)
  }

  async function search(event: FormEvent) {
    event.preventDefault()
    await loadHolidays()
  }

  async function addHoliday(event: FormEvent) {
    event.preventDefault()
    setError(null)
    try {
      await apiSend(
        'POST',
        '/api/admin/prazos/holidays',
        {
          uf,
          city: city.trim(),
          day: Number(newDay),
          month: Number(newMonth),
          year: newYear ? Number(newYear) : null,
          name: newName,
        },
        headers,
      )
      setNewDay('')
      setNewYear('')
      setNewName('')
      await loadHolidays()
    } catch (caught) {
      handleFailure(caught)
    }
  }

  async function removeHoliday(id: number) {
    setError(null)
    try {
      await apiSend('DELETE', `/api/admin/prazos/holidays/${id}`, undefined, headers)
      await loadHolidays()
    } catch (caught) {
      handleFailure(caught)
    }
  }

  if (!token) {
    return (
      <div className="tool-page tool-page--narrow">
        <header className="tool-page__header">
          <h1>Administração</h1>
          <p>Cadastre os feriados municipais usados pela Calculadora de prazos.</p>
        </header>
        <form className="form panel" onSubmit={signIn}>
          {notice && <p className="notice notice--error">{notice}</p>}
          <label className="field">
            <span>Token de administração</span>
            <input
              type="password"
              required
              autoComplete="off"
              value={tokenInput}
              onChange={(e) => setTokenInput(e.target.value)}
            />
          </label>
          <p className="hint">É o valor de ADMIN_TOKEN configurado no servidor.</p>
          <button className="button" type="submit">
            Entrar
          </button>
        </form>
      </div>
    )
  }

  const canAdd = Boolean(uf && city.trim())

  return (
    <div className="tool-page">
      <header className="tool-page__header">
        <h1>Feriados municipais</h1>
        <p>
          Os feriados nacionais e estaduais já vêm prontos. Aqui você cadastra os da sua cidade para
          a Calculadora de prazos considerar.
        </p>
      </header>

      {error && (
        <p role="alert" className="notice notice--error">
          {error}
        </p>
      )}

      <form className="form panel form--inline" onSubmit={search}>
        <label className="field">
          <span>Estado</span>
          <select required value={uf} onChange={(e) => setUf(e.target.value)}>
            <UfOptions />
          </select>
        </label>
        <label className="field">
          <span>Cidade</span>
          <input
            type="text"
            maxLength={120}
            value={city}
            onChange={(e) => setCity(e.target.value)}
          />
        </label>
        <button className="button button--secondary" type="submit">
          Ver feriados
        </button>
      </form>

      {holidays && (
        <section className="panel admin-list">
          {holidays.length === 0 ? (
            <p className="muted">Nenhum feriado cadastrado para este local.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th scope="col">Data</th>
                  <th scope="col">Feriado</th>
                  <th scope="col">Abrangência</th>
                  <th scope="col">
                    <span className="visually-hidden">Ações</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {holidays.map((h) => (
                  <tr key={h.id}>
                    <td>{holidayDate(h)}</td>
                    <td>{h.name}</td>
                    <td>{h.scope === 'city' ? titleCase(h.city ?? '') : 'Estadual'}</td>
                    <td>
                      {h.scope === 'city' && (
                        <button
                          type="button"
                          className="link-button"
                          onClick={() => removeHoliday(h.id)}
                        >
                          Excluir <span className="visually-hidden">{h.name}</span>
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          <form className="form form--add" onSubmit={addHoliday}>
            <h2>Adicionar feriado municipal</h2>
            {!canAdd && <p className="hint">Informe o estado e a cidade acima para adicionar.</p>}
            <div className="form__row form__row--date">
              <label className="field">
                <span>Dia</span>
                <input
                  type="number"
                  required
                  min={1}
                  max={31}
                  value={newDay}
                  onChange={(e) => setNewDay(e.target.value)}
                />
              </label>
              <label className="field">
                <span>Mês</span>
                <select value={newMonth} onChange={(e) => setNewMonth(e.target.value)}>
                  {MONTHS.map((name, index) => (
                    <option key={name} value={index + 1}>
                      {name}
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                <span>Ano (só se não se repetir)</span>
                <input
                  type="number"
                  min={1900}
                  max={2200}
                  value={newYear}
                  onChange={(e) => setNewYear(e.target.value)}
                />
              </label>
            </div>
            <label className="field">
              <span>Nome do feriado</span>
              <input
                type="text"
                required
                maxLength={200}
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
              />
            </label>
            <button className="button" type="submit" disabled={!canAdd}>
              Adicionar feriado
            </button>
          </form>
        </section>
      )}
    </div>
  )
}
