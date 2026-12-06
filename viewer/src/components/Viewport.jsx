import { Suspense } from 'react'
import { Canvas } from '@react-three/fiber'
import { GizmoHelper, GizmoViewport, OrbitControls, useProgress } from '@react-three/drei'
import { Model } from './Model'
import { Chip } from './ui'
import { fmtNumber } from '../lib/format'

function LoadingBadge() {
  const { active, progress } = useProgress()
  if (!active) return null

  return (
    <div className="pointer-events-none absolute inset-0 z-10 grid place-items-center">
      <div className="flex items-center gap-3 rounded-full border border-white/10 bg-ink-950/80 px-4 py-2 text-[11.5px] text-slate-300 shadow-lg backdrop-blur">
        <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-cyan-400/25 border-t-cyan-300" />
        Loading geometry
        <span className="font-mono-num text-cyan-200">{Math.round(progress)}%</span>
      </div>
    </div>
  )
}

export function Viewport({
  model,
  explode,
  section,
  overhang,
  hoveredId,
  onHover,
  onStats,
  autoRotate,
}) {
  const dimensions = model?.specs?.dimensions ?? []

  return (
    <div className="viewport-bg relative h-full w-full overflow-hidden">
      <Canvas
        dpr={[1, 2]}
        camera={{ position: [80, -100, 70], fov: 38, near: 0.5, far: 5000 }}
        gl={{ antialias: true, alpha: true, localClippingEnabled: true }}
        onCreated={({ camera, gl }) => {
          camera.up.set(0, 0, 1)
          camera.lookAt(0, 0, 0)
          gl.localClippingEnabled = true
          gl.setClearAlpha(0)
        }}
      >
        <ambientLight intensity={0.3} />
        <hemisphereLight args={['#b9d5ff', '#05080f', 0.34]} />
        <directionalLight position={[60, -40, 95]} intensity={1.15} color="#ffffff" />
        <directionalLight position={[-70, 35, 45]} intensity={0.4} color="#38bdf8" />
        <directionalLight position={[15, 85, -35]} intensity={0.3} color="#c084fc" />

        <Suspense fallback={null}>
          {model ? (
            <Model
              key={model.id}
              model={model}
              explode={explode}
              section={section}
              overhang={overhang}
              hoveredId={hoveredId}
              onHover={onHover}
              onStats={onStats}
            />
          ) : null}
        </Suspense>

        <OrbitControls
          makeDefault
          enableDamping
          dampingFactor={0.08}
          autoRotate={autoRotate}
          autoRotateSpeed={0.85}
          zoomSpeed={0.9}
        />

        <GizmoHelper alignment="bottom-right" margin={[72, 72]}>
          <GizmoViewport
            axisColors={['#f87171', '#4ade80', '#38bdf8']}
            labelColor="#e2e8f0"
            hideNegativeAxes={false}
          />
        </GizmoHelper>
      </Canvas>

      <div className="viewport-vignette pointer-events-none absolute inset-0" />

      {/* model identity */}
      <div className="pointer-events-none absolute left-5 top-4 z-10 max-w-[70%]">
        <div className="flex items-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_10px_2px_rgba(52,211,153,0.55)]" />
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-400">
            Live preview
          </span>
        </div>
        <h2 className="mt-1 text-[19px] font-semibold leading-tight tracking-tight text-white">
          {model?.name ?? 'Loading…'}
        </h2>
        <p className="mt-0.5 text-[11.5px] text-slate-400">{model?.subtitle}</p>
      </div>

      {/* quick facts */}
      <div className="pointer-events-none absolute right-4 top-4 z-10 flex flex-col items-end gap-1.5">
        <Chip tone="cyan">{model?.parts?.length ?? 0} parts</Chip>
        {dimensions.length === 3 ? (
          <Chip tone="slate">
            {dimensions.map((value) => fmtNumber(value, value % 1 === 0 ? 0 : 1)).join(' × ')} mm
          </Chip>
        ) : null}
        {overhang ? <Chip tone="amber">45° overhang analysis</Chip> : null}
        {section.enabled ? <Chip tone="violet">Section {section.axis.toUpperCase()}</Chip> : null}
      </div>

      {/* interaction hint */}
      <div className="pointer-events-none absolute bottom-4 left-5 z-10 flex flex-wrap items-center gap-x-3 gap-y-1 text-[10.5px] text-slate-500">
        <span>
          <span className="text-slate-400">Drag</span> orbit
        </span>
        <span className="text-slate-700">·</span>
        <span>
          <span className="text-slate-400">Scroll</span> zoom
        </span>
        <span className="text-slate-700">·</span>
        <span>
          <span className="text-slate-400">Right-drag</span> pan
        </span>
      </div>

      <LoadingBadge />
    </div>
  )
}
