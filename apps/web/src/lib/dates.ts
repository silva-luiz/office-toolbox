/** Dates travel as ISO strings (YYYY-MM-DD). Build them in local time, never UTC. */

function fromIso(iso: string): Date {
  const [year, month, day] = iso.split('-').map(Number)
  return new Date(year, month - 1, day)
}

export function formatDate(iso: string): string {
  return new Intl.DateTimeFormat('pt-BR').format(fromIso(iso))
}

export function weekdayName(iso: string): string {
  return new Intl.DateTimeFormat('pt-BR', { weekday: 'long' }).format(fromIso(iso))
}

export function todayIso(): string {
  const now = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}
