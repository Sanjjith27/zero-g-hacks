export const cn = (...values) => values.filter(Boolean).join(' ')

export const fmtNumber = (value, digits = 0) =>
  Number(value ?? 0).toLocaleString('en-US', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })

export const fmtMinutes = (minutes) => {
  const total = Math.max(1, Math.round(Number(minutes) || 0))
  const hours = Math.floor(total / 60)
  const rest = total % 60
  return hours ? `${hours}h ${String(rest).padStart(2, '0')}m` : `${rest}m`
}

export const fmtMm = (value, digits = 2) => `${fmtNumber(value, digits)} mm`
