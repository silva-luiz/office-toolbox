/** Icons for tool cards, keyed by the manifest's `icon` name. */
const PATHS: Record<string, string> = {
  calendar:
    'M7 3v3M17 3v3M3.5 9h17M5.5 5h13A2 2 0 0 1 20.5 7v12a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM8 13h2M14 13h2M8 17h2',
  file: 'M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5ZM14 3v5h5M9 14l3 3 3-3M12 17v-6',
}
const FALLBACK = 'M4 7h16M4 12h16M4 17h10'

export function ToolIcon({ name }: { name: string }) {
  return (
    <svg
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <path d={PATHS[name] ?? FALLBACK} />
    </svg>
  )
}
