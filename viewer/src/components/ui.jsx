import { cn } from '../lib/format'

export function Card({ title, subtitle, right, children, className }) {
  return (
    <section
      className={cn(
        'rounded-xl border border-white/[0.07] bg-gradient-to-b from-white/[0.05] to-white/[0.012] p-3.5 shadow-panel',
        className,
      )}
    >
      <div className="mb-3 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-[12.5px] font-semibold tracking-tight text-slate-100">{title}</h2>
          {subtitle ? <p className="mt-0.5 text-[11px] leading-snug text-slate-500">{subtitle}</p> : null}
        </div>
        {right ? <div className="shrink-0">{right}</div> : null}
      </div>
      {children}
    </section>
  )
}

export function Slider({
  label,
  value,
  valueLabel,
  onChange,
  min = 0,
  max = 100,
  step = 1,
  accent = '#22d3ee',
  disabled = false,
}) {
  const span = max - min || 1
  const pct = Math.min(100, Math.max(0, ((value - min) / span) * 100))
  const track = `linear-gradient(to right, ${accent} 0%, ${accent} ${pct}%, rgba(148,163,184,0.16) ${pct}%, rgba(148,163,184,0.16) 100%)`

  return (
    <div className={cn(disabled && 'opacity-60')}>
      <div className="mb-2 flex items-baseline justify-between gap-3">
        <span className="text-[10.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">
          {label}
        </span>
        <span className="font-mono-num rounded-md bg-white/[0.05] px-2 py-0.5 text-[11px] text-slate-200 ring-1 ring-white/[0.07]">
          {valueLabel}
        </span>
      </div>
      <input
        type="range"
        className="slider"
        min={min}
        max={max}
        step={step}
        value={value}
        disabled={disabled}
        aria-label={label}
        onChange={(event) => onChange(Number(event.target.value))}
        style={{ '--accent': accent, background: track }}
      />
    </div>
  )
}

export function Switch({ checked, onChange, label, description, accent = '#22d3ee' }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className="group flex w-full items-center justify-between gap-3 rounded-lg text-left"
    >
      <span className="min-w-0">
        <span className="block text-[13px] font-medium text-slate-200">{label}</span>
        {description ? (
          <span className="mt-0.5 block text-[11px] leading-snug text-slate-500">{description}</span>
        ) : null}
      </span>
      <span
        className={cn(
          'relative h-6 w-11 shrink-0 rounded-full transition-colors duration-200',
          checked ? '' : 'bg-slate-700/80 ring-1 ring-inset ring-white/10',
        )}
        style={checked ? { background: accent } : undefined}
      >
        <span
          className={cn(
            'absolute top-0.5 h-5 w-5 rounded-full bg-white shadow-md transition-all duration-200',
            checked ? 'left-[22px]' : 'left-0.5',
          )}
        />
      </span>
    </button>
  )
}

export function Segmented({ options, value, onChange, disabled = false, accent = '#22d3ee' }) {
  return (
    <div
      className={cn(
        'flex gap-1 rounded-lg border border-white/[0.07] bg-black/25 p-1',
        disabled && 'opacity-45',
      )}
    >
      {options.map((option) => {
        const active = option.value === value
        return (
          <button
            key={option.value}
            type="button"
            disabled={disabled}
            onClick={() => onChange(option.value)}
            className={cn(
              'flex-1 rounded-md px-2 py-1 text-[11.5px] font-medium transition-colors',
              active ? 'text-white' : 'text-slate-400 hover:text-slate-200',
              disabled ? 'cursor-not-allowed' : 'cursor-pointer',
            )}
            style={
              active
                ? {
                    background: `color-mix(in srgb, ${accent} 18%, transparent)`,
                    boxShadow: `inset 0 0 0 1px color-mix(in srgb, ${accent} 45%, transparent)`,
                  }
                : undefined
            }
          >
            {option.label}
          </button>
        )
      })}
    </div>
  )
}

export function Chip({ children, tone = 'slate' }) {
  const tones = {
    slate: 'bg-white/[0.05] text-slate-300 ring-white/[0.08]',
    cyan: 'bg-cyan-400/10 text-cyan-200 ring-cyan-300/25',
    amber: 'bg-amber-400/10 text-amber-200 ring-amber-300/25',
    violet: 'bg-violet-400/10 text-violet-200 ring-violet-300/25',
  }
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[10.5px] font-medium ring-1 ring-inset',
        tones[tone] ?? tones.slate,
      )}
    >
      {children}
    </span>
  )
}

export function Stat({ label, value, hint }) {
  return (
    <div className="flex items-baseline justify-between gap-3 py-[5px]">
      <span className="text-[11.5px] text-slate-500">{label}</span>
      <span className="font-mono-num text-right text-[12px] font-medium text-slate-200">
        {value}
        {hint ? <span className="ml-1 text-[10px] font-normal text-slate-500">{hint}</span> : null}
      </span>
    </div>
  )
}
