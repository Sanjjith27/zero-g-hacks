import { cn } from '../lib/format'

function GearMark({ className }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M12 15.2a3.2 3.2 0 1 0 0-6.4 3.2 3.2 0 0 0 0 6.4Z"
        stroke="currentColor"
        strokeWidth="1.6"
      />
      <path
        d="M19.4 13.1a7.7 7.7 0 0 0 0-2.2l1.7-1.3-1.8-3.1-2 .8a7.6 7.6 0 0 0-1.9-1.1L15.1 4h-3.6l-.3 2.2c-.7.3-1.3.6-1.9 1.1l-2-.8-1.8 3.1 1.7 1.3a7.7 7.7 0 0 0 0 2.2l-1.7 1.3 1.8 3.1 2-.8c.6.5 1.2.8 1.9 1.1l.3 2.2h3.6l.3-2.2c.7-.3 1.3-.6 1.9-1.1l2 .8 1.8-3.1-1.7-1.3Z"
        stroke="currentColor"
        strokeWidth="1.4"
        strokeLinejoin="round"
      />
    </svg>
  )
}

function RotateIcon({ className }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className} aria-hidden="true">
      <path
        d="M20 12a8 8 0 1 1-2.7-6M20 4v5h-5"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export function Header({ models, modelId, onSelect, autoRotate, onToggleAutoRotate }) {
  return (
    <header className="relative z-20 flex flex-wrap items-center gap-x-5 gap-y-3 border-b border-white/[0.06] bg-ink-900/85 px-4 py-3 backdrop-blur-xl sm:px-6">
      <div className="flex items-center gap-3">
        <div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-cyan-400/25 to-indigo-500/20 ring-1 ring-cyan-300/30">
          <GearMark className="h-5 w-5 text-cyan-300" />
        </div>
        <div className="leading-tight">
          <h1 className="text-[15px] font-semibold tracking-tight text-white">DfAM Inspector</h1>
          <p className="text-[11px] text-slate-500">Zero-G Hacks · print-in-place CAD</p>
        </div>
      </div>

      <div className="ml-auto flex flex-wrap items-center gap-2">
        <div className="flex gap-1 rounded-lg border border-white/[0.08] bg-white/[0.03] p-1">
          {models.map((model) => {
            const active = model.id === modelId
            return (
              <button
                key={model.id}
                type="button"
                onClick={() => onSelect(model.id)}
                className={cn(
                  'rounded-md px-3 py-1.5 text-[11.5px] font-medium transition-colors',
                  active
                    ? 'bg-cyan-400/15 text-cyan-100 shadow-[inset_0_0_0_1px_rgba(34,211,238,0.35)]'
                    : 'text-slate-400 hover:bg-white/[0.04] hover:text-slate-200',
                )}
              >
                {model.name}
              </button>
            )
          })}
        </div>

        <button
          type="button"
          onClick={onToggleAutoRotate}
          aria-pressed={autoRotate}
          className={cn(
            'flex items-center gap-1.5 rounded-lg border px-3 py-2 text-[11.5px] font-medium transition-colors',
            autoRotate
              ? 'border-cyan-300/35 bg-cyan-400/10 text-cyan-200'
              : 'border-white/[0.08] bg-white/[0.03] text-slate-400 hover:text-slate-200',
          )}
        >
          <RotateIcon className={cn('h-3.5 w-3.5', autoRotate && 'animate-[spin_6s_linear_infinite]')} />
          Auto-rotate
        </button>
      </div>
    </header>
  )
}
