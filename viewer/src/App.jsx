import { useCallback, useEffect, useMemo, useState } from 'react'
import { Header } from './components/Header'
import { Viewport } from './components/Viewport'
import { ControlPanel } from './components/ControlPanel'
import { SpecsCard } from './components/SpecsCard'

const MANIFEST_URL = `${import.meta.env.BASE_URL}models/manifest.json`

const INITIAL_SECTION = { enabled: false, axis: 'x', t: 0.5 }

function Centered({ children }) {
  return <div className="grid h-full place-items-center p-6">{children}</div>
}

export default function App() {
  const [manifest, setManifest] = useState(null)
  const [error, setError] = useState(null)
  const [modelId, setModelId] = useState(null)
  const [explode, setExplode] = useState(0)
  const [section, setSection] = useState(INITIAL_SECTION)
  const [overhang, setOverhang] = useState(false)
  const [autoRotate, setAutoRotate] = useState(false)
  const [hoveredId, setHoveredId] = useState(null)
  const [stats, setStats] = useState(null)

  useEffect(() => {
    let cancelled = false

    fetch(MANIFEST_URL)
      .then((response) => {
        if (!response.ok) throw new Error(`manifest request failed (${response.status})`)
        return response.json()
      })
      .then((data) => {
        if (cancelled) return
        setManifest(data)
        setModelId((current) => current ?? data.models?.[0]?.id ?? null)
      })
      .catch((cause) => {
        if (!cancelled) setError(cause)
      })

    return () => {
      cancelled = true
    }
  }, [])

  const model = useMemo(() => {
    if (!manifest) return null
    return manifest.models.find((entry) => entry.id === modelId) ?? manifest.models[0] ?? null
  }, [manifest, modelId])

  const selectModel = useCallback((id) => {
    setModelId(id)
    setHoveredId(null)
  }, [])

  const handleStats = useCallback((next) => setStats(next), [])
  const handleHover = useCallback((id) => setHoveredId(id), [])

  if (error) {
    return (
      <Centered>
        <div className="w-full max-w-md rounded-2xl border border-rose-400/20 bg-rose-500/[0.06] p-6 text-center">
          <h1 className="text-base font-semibold text-rose-200">Could not load the model manifest</h1>
          <p className="mt-2 text-[12.5px] text-slate-400">{String(error.message)}</p>
          <p className="mt-4 rounded-lg bg-black/35 p-3 text-left font-mono text-[11px] leading-relaxed text-slate-400">
            .venv\Scripts\python.exe tools\export_viewer_models.py
          </p>
          <p className="mt-3 text-[11px] text-slate-500">
            Then reload — the script writes <span className="text-slate-300">viewer/public/models</span>.
          </p>
        </div>
      </Centered>
    )
  }

  if (!manifest) {
    return (
      <Centered>
        <div className="flex items-center gap-3 text-[12.5px] text-slate-400">
          <span className="h-4 w-4 animate-spin rounded-full border-2 border-cyan-400/25 border-t-cyan-300" />
          Loading manifest…
        </div>
      </Centered>
    )
  }

  return (
    <div className="flex h-[100dvh] flex-col overflow-hidden bg-ink-950">
      <Header
        models={manifest.models}
        modelId={model?.id}
        onSelect={selectModel}
        autoRotate={autoRotate}
        onToggleAutoRotate={() => setAutoRotate((value) => !value)}
      />

      <main className="flex min-h-0 flex-1 flex-col lg:flex-row">
        <section className="relative h-[52vh] min-h-[320px] shrink-0 lg:h-auto lg:min-h-0 lg:flex-1">
          <Viewport
            model={model}
            explode={explode}
            section={section}
            overhang={overhang}
            hoveredId={hoveredId}
            onHover={handleHover}
            onStats={handleStats}
            autoRotate={autoRotate}
          />
        </section>

        <aside className="thin-scroll min-h-0 flex-1 space-y-3 overflow-y-auto border-t border-white/[0.06] bg-ink-900/70 p-3 lg:w-[372px] lg:flex-none lg:border-l lg:border-t-0 xl:w-[400px]">
          <ControlPanel
            model={model}
            explode={explode}
            onExplode={setExplode}
            section={section}
            onSection={setSection}
            overhang={overhang}
            onOverhang={setOverhang}
            stats={stats}
            hoveredId={hoveredId}
            onHover={handleHover}
          />

          <SpecsCard model={model} />

          <footer className="px-1 pb-2 text-[10px] leading-relaxed text-slate-600">
            Geometry generated with{' '}
            <span className="text-slate-400">build123d</span> · STEP and STL exports live in{' '}
            <span className="font-mono text-slate-500">exports/benchmarks</span>. Units are
            millimetres, Z is up, and the build plate is at Z = 0.
          </footer>
        </aside>
      </main>
    </div>
  )
}
