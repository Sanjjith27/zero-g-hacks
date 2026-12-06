import React from 'react'
import ReactDOM from 'react-dom/client'
import * as THREE from 'three'
import App from './App'
import './index.css'

// Vertex colours are authored in sRGB; make sure three converts them into its
// linear working space so the analysis palette renders at the intended values.
THREE.ColorManagement.enabled = true

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
