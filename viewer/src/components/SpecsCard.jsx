import { Card, Chip, Stat } from './ui'
import { fmtMinutes, fmtNumber } from '../lib/format'

const KEY_PARAMS = [
  { key: 'minClearance', label: 'Min clearance', unit: 'mm', digits: 2, accent: 'text-cyan-300' },
  { key: 'nozzle', label: 'Nozzle', unit: 'mm', digits: 1, accent: 'text-slate-200' },
  { key: 'layerHeight', label: 'Layer height', unit: 'mm', digits: 2, accent: 'text-slate-200' },
]

export function SpecsCard({ model }) {
  const specs = model?.specs ?? {}
  const dimensions = specs.dimensions ?? [0, 0, 0]

  return (
    <Card
      title="Engineering specs"
      subtitle="Manufacturing envelope and print estimate."
      right={<Chip tone="cyan">{specs.infill ?? '—'}</Chip>}
    >
      <div className="rounded-lg border border-white/[0.06] bg-black/25 p-3">
        <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
          Bounding box
        </span>
        <div className="mt-1 flex items-baseline gap-1.5">
          <span className="font-mono-num text-[22px] font-semibold leading-none text-white">
            {dimensions.map((value) => fmtNumber(value, value % 1 === 0 ? 0 : 2)).join(' × ')}
          </span>
          <span className="text-[11px] text-slate-500">mm</span>
        </div>
        <p className="mt-1.5 text-[10.5px] text-slate-500">
          Fits the 200 × 200 × 200 mm build volume with margin.
        </p>
      </div>

      <div className="mt-2.5 grid grid-cols-2 gap-2">
        {KEY_PARAMS.map((param) => (
          <div
            key={param.key}
            className="rounded-lg border border-white/[0.06] bg-white/[0.025] px-2.5 py-2"
          >
            <div className="text-[10px] uppercase tracking-[0.12em] text-slate-500">{param.label}</div>
            <div className={`font-mono-num mt-0.5 text-[13px] font-semibold ${param.accent}`}>
              {fmtNumber(specs[param.key] ?? 0, param.digits)}
              <span className="ml-1 text-[10px] font-normal text-slate-500">{param.unit}</span>
            </div>
          </div>
        ))}
        <div className="rounded-lg border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
          <div className="text-[10px] uppercase tracking-[0.12em] text-slate-500">Infill</div>
          <div className="font-mono-num mt-0.5 text-[13px] font-semibold text-violet-300">
            {specs.infill ?? '—'}
          </div>
        </div>
      </div>

      <div className="mt-3 divide-y divide-white/[0.05]">
        <Stat label="Parts" value={fmtNumber(specs.partCount ?? model?.parts?.length ?? 0)} />
        <Stat label="Solid volume" value={fmtNumber(specs.volume ?? 0)} hint="mm³" />
        <Stat label="Material" value={fmtNumber(specs.materialVolume ?? 0)} hint="mm³" />
        <Stat label="Filament" value={fmtNumber(specs.filamentLength ?? 0)} hint="mm" />
        <Stat label="Est. weight" value={fmtNumber(specs.weight ?? 0, 1)} hint="g" />
        <Stat label="Est. print time" value={fmtMinutes(specs.printTimeMinutes ?? 0)} />
        <Stat label="Layers" value={fmtNumber(specs.layerCount ?? 0)} hint="× 0.20 mm" />
      </div>

      <p className="mt-2.5 text-[10px] leading-relaxed text-slate-600">
        Estimates assume PLA at a 0.4 mm nozzle, 15% gyroid infill and shell-equivalent flow.
      </p>
    </Card>
  )
}
