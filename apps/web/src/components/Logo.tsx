/** Brand mark: an orange toolbox with a cut-out handle. Decorative; the name is text. */
export function LogoMark({ size = 28 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true" focusable="false">
      <path
        d="M11 9V6.5A2.5 2.5 0 0 1 13.5 4h5A2.5 2.5 0 0 1 21 6.5V9"
        fill="none"
        stroke="var(--orange)"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
      <rect x="3" y="9" width="26" height="19" rx="3.5" fill="var(--orange)" />
      <rect x="3" y="16" width="26" height="2.5" fill="var(--ink)" opacity="0.35" />
      <rect x="13.5" y="14" width="5" height="6.5" rx="1.2" fill="var(--ink)" />
    </svg>
  )
}
