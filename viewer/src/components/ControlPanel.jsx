import { Card, Chip, Segmented, Slider, Switch } from './ui'
import { cn, fmtNumber } from '../lib/format'

function QuickButton({ children, active, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        'rounded-md px-2 py-1 text-[10.5px] font-medium transition-colors',
        active
          ? 'bg-cyan-400/15 text-cyan-200 ring-1 ring-inset ring-cyan-300/30'
          : 'bg-white/[0.04] text-slate-400 ring-1 ring-inset ring-white/[0.06] hover:text-slate-200',
      )}
    >
      {children}
    </button>
  )
}

function LegendRow({ color, label, hint }) {
  return (
    <div className="flex items-center gap-2">
      <span
        className="h-2.5 w-2.5 shrink-0 rounded-[3px] ring-1 ring-inset ring-white/20"
        style={{ background: color }}
      />
      <span className="text-[11.5px] text-slate-300">{label}</span>
      <span className="ml-auto text-[10.5px] text-slate-500">{hint}</span>
    </div>
  )
}

export function ControlPanel({
  model,
  explode,
  onExplode,
  section,
  onSection,
  overhang,
  onOverhang,
  stats,
  hoveredId,
  onHover,
}) {
  const explodePct = Math.round(explode * 100)
  const sectionPct = Math.round(section.t * 100)
  const overhangPct = Math.round((stats?.ratio ?? 0) * 1000) / 10

  return (
    <>
      <Card
        title="Exploded view"
        subtitle="Translate each sub-part along its assembly vector."
        right={<Chip tone="cyan">{explodePct}%</Chip>}
      >
        <Slider
          label="Separation"
          value={explodePct}
          valueLabel={`${explodePct}%`}
          onChange={(value) => onExplode(value / 100)}
        />
        <div className="mt-3 flex gap-1.5">
          <QuickButton active={explodePct === 0} onClick={() => onExplode(0)}>
            Assembled
          </QuickButton>
          <QuickButton active={explodePct === 50} onClick={() => onExplode(0.5)}>
            50%
          </QuickButton>
          <QuickButton active={explodePct === 100} onClick={() => onExplode(1)}>
            Full
          </QuickButton>
        </div>
      </Card>

      <Card
        title="Cross-section"
        subtitle="Live clipping plane through the solid."
        right={<Chip tone={section.enabled ? 'violet' : 'slate'}>{section.enabled ? 'On' : 'Off'}</Chip>}
      >
        <Switch
          checked={section.enabled}
          onChange={(value) => onSection({ ...section, enabled: value })}
          label="Slice the model"
          description="Keeps everything behind the plane so the interior stays visible."
          accent="#a78bfa"
        />

        <div className="mt-3">
          <span className="mb-1.5 block text-[10.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">
            Axis
          </span>
          <Segmented
            value={section.axis}
            disabled={!section.enabled}
            accent="#a78bfa"
            onChange={(axis) => onSection({ ...section, axis })}
            options={[
              { value: 'x', label: 'X' },
              { value: 'y', label: 'Y' },
              { value: 'z', label: 'Z' },
            ]}
          />
        </div>

        <div className="mt-3">
          <Slider
            label="Cut depth"
            value={sectionPct}
            valueLabel={`${sectionPct}%`}
            disabled={!section.enabled}
            accent="#a78bfa"
            onChange={(value) => onSection({ ...section, t: value / 100 })}
          />
        </div>
      </Card>

      <Card
        title="45° overhang check"
        subtitle="Face normals against the Z-up build plate."
        right={<Chip tone={overhang ? 'amber' : 'slate'}>{overhang ? 'On' : 'Off'}</Chip>}
      >
        <Switch
          checked={overhang}
          onChange={onOverhang}
          label="Highlight unsupported faces"
          description="Surfaces steeper than 45° from the build plate turn warning orange."
          accent="#fb923c"
        />

        <div className="mt-3 space-y-1.5 rounded-lg border border-white/[0.06] bg-black/20 p-2.5">
          <LegendRow color="#f97316" label="Overhang > 45°" hint="needs support" />
          <LegendRow color="#0891b2" label="Safe overhang" hint="prints clean" />
          <LegendRow color="#64748b" label="Walls & tops" hint="self-supporting" />
        </div>

        <div className="mt-2 flex items-center justify-between text-[11px]">
          <span className="text-slate-500">Overhanging surface area</span>
          <span className="font-mono-num text-slate-200">
            {overhangPct}%
            <span className="ml-1 text-[10px] text-slate-500">
              ({fmtNumber(stats?.overhangArea ?? 0, 0)} mm²)
            </span>
          </span>
        </div>
        {overhang && overhangPct < 0.5 ? (
          <p className="mt-1.5 flex items-center gap-1.5 text-[10.5px] text-emerald-300">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            Support-free at this orientation.
          </p>
        ) : null}
      </Card>

      <Card
        title="Sub-parts"
        subtitle="Hover a row to isolate it in the viewport."
        right={<Chip tone="slate">{model?.parts?.length ?? 0}</Chip>}
      >
        <div className="space-y-1">
          {(model?.parts ?? []).map((part) => {
            const active = hoveredId === part.id
            return (
              <button
                key={part.id}
                type="button"
                onMouseEnter={() => onHover(part.id)}
                onMouseLeave={() => onHover(null)}
                onFocus={() => onHover(part.id)}
                onBlur={() => onHover(null)}
                className={cn(
                  'flex w-full items-center gap-2.5 rounded-lg px-2 py-1.5 text-left transition-colors',
                  active ? 'bg-white/[0.07]' : 'hover:bg-white/[0.04]',
                )}
              >
                <span
                  className="h-2.5 w-2.5 shrink-0 rounded-full ring-1 ring-inset ring-white/25"
                  style={{ background: part.color }}
                />
                <span className="truncate text-[12px] text-slate-300">{part.name}</span>
                <span className="ml-auto font-mono-num text-[10px] text-slate-600">
                  {part.triangles ? `${fmtNumber(part.triangles)} tri` : ''}
                </span>
              </button>
            )
          })}
        </div>
      </Card>
    </>
  )
}
