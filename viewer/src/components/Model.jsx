import { useEffect, useMemo } from 'react'
import { useLoader, useThree } from '@react-three/fiber'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import * as THREE from 'three'

const OVERHANG_LIMIT = -Math.cos(THREE.MathUtils.degToRad(45))
const WARN = new THREE.Color('#f97316')
const SAFE = new THREE.Color('#0891b2')
const WALL = new THREE.Color('#64748b')

const AXIS_INDEX = { x: 0, y: 1, z: 2 }
const AXIS_NORMAL = {
  x: new THREE.Vector3(-1, 0, 0),
  y: new THREE.Vector3(0, -1, 0),
  z: new THREE.Vector3(0, 0, -1),
}

const _a = new THREE.Vector3()
const _b = new THREE.Vector3()
const _c = new THREE.Vector3()

/**
 * Paint every triangle by its normal (STL files are non-indexed, so a vertex
 * colour map is effectively a face colour map).
 *
 *   n.z < -cos(45°)  -> overhang, needs support  (orange)
 *   n.z <  0         -> downward but printable   (cyan)
 *   otherwise        -> wall / top surface       (slate)
 */
function analyseGeometry(geometry, bedZ) {
  if (!geometry.getAttribute('normal')) geometry.computeVertexNormals()

  const normal = geometry.getAttribute('normal')
  const position = geometry.getAttribute('position')
  const count = normal.count
  const colors = new Float32Array(count * 3)

  let overhangArea = 0
  let totalArea = 0

  for (let i = 0; i + 2 < count; i += 3) {
    const nz = (normal.getZ(i) + normal.getZ(i + 1) + normal.getZ(i + 2)) / 3
    const z = (position.getZ(i) + position.getZ(i + 1) + position.getZ(i + 2)) / 3
    // A downward face sitting on the build plate is supported by the bed, so
    // it must not be reported as an overhang.
    const onBed = nz < -0.5 && z <= bedZ + 0.35
    const color = onBed ? WALL : nz < OVERHANG_LIMIT ? WARN : nz < -0.02 ? SAFE : WALL
    // Bake a soft top-light so the unlit analysis view still reads as a solid.
    const shade = 0.7 + 0.3 * (nz * 0.5 + 0.5)

    for (let k = 0; k < 3; k += 1) {
      const offset = (i + k) * 3
      colors[offset] = color.r * shade
      colors[offset + 1] = color.g * shade
      colors[offset + 2] = color.b * shade
    }

    _a.fromBufferAttribute(position, i)
    _b.fromBufferAttribute(position, i + 1)
    _c.fromBufferAttribute(position, i + 2)
    const area = _b.sub(_a).cross(_c.sub(_a)).length() * 0.5
    totalArea += area
    if (!onBed && nz < OVERHANG_LIMIT) overhangArea += area
  }

  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3))
  return { overhangArea, totalArea }
}

function analysisFor(geometry, bedZ) {
  const cached = geometry.userData.dfam
  if (cached && cached.bedZ === bedZ) return cached
  const result = { ...analyseGeometry(geometry, bedZ), bedZ }
  geometry.userData.dfam = result
  return result
}

export function Model({ model, explode, section, overhang, hoveredId, onHover, onStats }) {
  const urls = useMemo(() => model.parts.map((part) => part.file), [model])
  const loaded = useLoader(STLLoader, urls)
  const geometries = useMemo(() => (Array.isArray(loaded) ? loaded : [loaded]), [loaded])

  const { camera, controls, invalidate, size: view } = useThree()

  const bounds = useMemo(() => {
    const box = new THREE.Box3()
    for (const geometry of geometries) {
      if (!geometry.boundingBox) geometry.computeBoundingBox()
      box.union(geometry.boundingBox)
    }
    return box
  }, [urls]) // eslint-disable-line react-hooks/exhaustive-deps

  const center = useMemo(() => bounds.getCenter(new THREE.Vector3()), [bounds])
  const size = useMemo(() => bounds.getSize(new THREE.Vector3()), [bounds])

  const stats = useMemo(() => {
    const bedZ = bounds.min.z
    let overhangArea = 0
    let totalArea = 0
    for (const geometry of geometries) {
      const result = analysisFor(geometry, bedZ)
      overhangArea += result.overhangArea
      totalArea += result.totalArea
    }
    return { overhangArea, totalArea, ratio: totalArea ? overhangArea / totalArea : 0 }
  }, [urls, bounds])

  useEffect(() => {
    onStats(stats)
  }, [stats, onStats])

  // Frame the camera on the model bounding sphere (Z stays up).  The radius
  // also reserves room for the fully exploded state, and the fit uses the
  // narrower of the vertical and horizontal fields of view so portrait
  // viewports do not crop the model.
  useEffect(() => {
    const explosion = Math.max(
      0,
      ...model.parts.map((part) => {
        const [x = 0, y = 0, z = 0] = part.explode ?? []
        return Math.hypot(x, y, z)
      }),
    )
    const radius = Math.max(1, size.length() / 2 + explosion * 0.6)
    const vFov = THREE.MathUtils.degToRad(camera.fov)
    const aspect = view.width / Math.max(1, view.height)
    const hFov = 2 * Math.atan(Math.tan(vFov / 2) * aspect)
    const fitFov = Math.min(vFov, hFov)
    const distance = (radius / Math.sin(fitFov / 2)) * 1.15

    camera.position.copy(new THREE.Vector3(0.82, -1.15, 1.02).normalize().multiplyScalar(distance))
    camera.up.set(0, 0, 1)
    camera.lookAt(0, 0, 0)
    camera.near = Math.max(0.1, distance / 250)
    camera.far = distance * 25
    camera.updateProjectionMatrix()

    if (controls) {
      controls.target.set(0, 0, 0)
      controls.minDistance = radius * 0.45
      controls.maxDistance = radius * 9
      controls.update()
    }

    // A tilted box projects asymmetrically about the principal point, which
    // makes the model sit a little low on screen.  Shift the projection by the
    // projected box centre instead of moving the orbit target.
    camera.updateMatrixWorld(true)
    const projectedY = []
    for (const x of [-size.x / 2, size.x / 2]) {
      for (const y of [-size.y / 2, size.y / 2]) {
        for (const z of [-size.z / 2, size.z / 2]) {
          projectedY.push(new THREE.Vector3(x, y, z).project(camera).y)
        }
      }
    }
    const midY = (Math.min(...projectedY) + Math.max(...projectedY)) / 2
    const lift = THREE.MathUtils.clamp(-midY / 2, -0.12, 0.12)
    const width = Math.max(1, view.width)
    const height = Math.max(1, view.height)
    camera.setViewOffset(width, height, 0, lift * height, width, height)
    camera.updateProjectionMatrix()

    invalidate?.()
  }, [urls, size, model, camera, controls, invalidate, view.width, view.height])

  const clipPlane = useMemo(() => {
    const axis = AXIS_INDEX[section.axis] ?? 0
    const normal = AXIS_NORMAL[section.axis] ?? AXIS_NORMAL.x
    if (!section.enabled) return new THREE.Plane(normal.clone(), 1e6)

    const min = bounds.min.getComponent(axis)
    const max = bounds.max.getComponent(axis)
    const margin = Math.max(0.5, (max - min) * 0.02)
    const travel = max - min + margin * 2
    const constant = max + margin - travel * section.t
    return new THREE.Plane(normal.clone(), constant)
  }, [bounds, section.enabled, section.axis, section.t])

  const clipPlanes = useMemo(() => [clipPlane], [clipPlane])

  const bedZ = -size.z / 2
  const footprint = Math.max(size.x, size.y)
  const plateRadius = Math.max(footprint * 0.62, 8)
  const gridSize = Math.max(120, footprint * 3)

  return (
    <group>
      {/* build plate + grid, both on the model's Z = 0 print bed */}
      <mesh position={[0, 0, bedZ - 0.08]} renderOrder={-3}>
        <circleGeometry args={[plateRadius, 96]} />
        <meshBasicMaterial color="#0a1322" />
      </mesh>
      <mesh position={[0, 0, bedZ - 0.05]} renderOrder={-2}>
        <ringGeometry args={[plateRadius, plateRadius + 0.3, 128]} />
        <meshBasicMaterial color="#22d3ee" transparent opacity={0.22} />
      </mesh>
      <gridHelper
        args={[gridSize, Math.round(gridSize / 5), '#1c2b42', '#101a2a']}
        position={[0, 0, bedZ - 0.1]}
        rotation={[Math.PI / 2, 0, 0]}
        renderOrder={-1}
      />

      {geometries.map((geometry, index) => {
        const part = model.parts[index]
        const [ex = 0, ey = 0, ez = 0] = part.explode ?? []
        const hovered = hoveredId === part.id

        return (
          <mesh
            key={part.id}
            geometry={geometry}
            position={[
              -center.x + ex * explode,
              -center.y + ey * explode,
              -center.z + ez * explode,
            ]}
            onPointerOver={(event) => {
              event.stopPropagation()
              onHover(part.id)
            }}
            onPointerOut={(event) => {
              event.stopPropagation()
              onHover(null)
            }}
          >
            {overhang ? (
              <meshBasicMaterial
                key="analysis"
                vertexColors
                toneMapped={false}
                side={THREE.DoubleSide}
                clippingPlanes={clipPlanes}
              />
            ) : (
              <meshStandardMaterial
                key="solid"
                color={part.color}
                metalness={0.3}
                roughness={0.38}
                side={THREE.DoubleSide}
                clippingPlanes={clipPlanes}
                emissive={hovered ? '#22d3ee' : '#000000'}
                emissiveIntensity={hovered ? 0.28 : 0}
                envMapIntensity={1}
              />
            )}
          </mesh>
        )
      })}
    </group>
  )
}
