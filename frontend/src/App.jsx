import { useState, useEffect } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

const DITHER_OPTIONS = [
  { value: 'nearest', label: 'Nearest (No dithering)' },
  { value: 'floydsteinberg', label: 'Floyd-Steinberg' },
  { value: 'falsefloydsteinberg', label: 'False Floyd-Steinberg' },
  { value: 'stucki', label: 'Stucki' },
  { value: 'atkinson', label: 'Atkinson' },
  { value: 'jarvis', label: 'Jarvis-Judice-Ninke' },
  { value: 'burkes', label: 'Burkes' },
  { value: 'sierra', label: 'Sierra' },
  { value: 'twosierra', label: 'Two-Row Sierra' },
  { value: 'sierralite', label: 'Sierra Lite' },
]

function App() {
  const [apiKey, setApiKey] = useState('')
  const [provider, setProvider] = useState('gemini')
  const [model, setModel] = useState('gemini-2.5-flash-image')
  const [palette, setPalette] = useState('')
  const [palettes, setPalettes] = useState([])
  const [dither, setDither] = useState('nearest')
  const [pixelSize, setPixelSize] = useState(8)
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch(`${API_URL}/images/palettes`)
      .then(res => res.json())
      .then(data => setPalettes(data.palettes))
      .catch(err => console.error('Failed to load palettes:', err))
  }, [])

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setPreview(URL.createObjectURL(selectedFile))
      setResult(null)
      setError('')
    }
  }

  const handleConvert = async () => {
    if (!file) {
      setError('Please select an image')
      return
    }

    if (provider !== 'local' && !apiKey) {
      setError('API key is required for AI providers')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    const formData = new FormData()
    formData.append('file', file)

    const options = {
      provider,
      api_key: apiKey || null,
      model: model || null,
      palette: palette || null
    }

    if (provider === 'local') {
      options.dither = dither
      options.pixel_size = pixelSize
    }

    formData.append('options', JSON.stringify(options))

    try {
      const response = await fetch(`${API_URL}/images/convert`, {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Conversion failed')
      }

      const blob = await response.blob()
      setResult(URL.createObjectURL(blob))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>🎮 PixelArt AI</h1>
      <p className="subtitle">Convert images to pixel art</p>

      <div className="form-group">
        <label>Provider</label>
        <select value={provider} onChange={(e) => setProvider(e.target.value)}>
          <option value="gemini">Google Gemini</option>
          <option value="local">Local (No AI)</option>
        </select>
      </div>

      {provider === 'gemini' && (
        <>
          <div className="form-group">
            <label>API Key</label>
            <input
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              placeholder="Enter your Google AI API key"
            />
          </div>
          <div className="form-group">
            <label>Model</label>
            <select value={model} onChange={(e) => setModel(e.target.value)}>
              <option value="gemini-2.5-flash-image">Gemini 2.5 Flash Image (Fast)</option>
              <option value="gemini-3-pro-image-preview">Gemini 3 Pro Image (High Quality)</option>
            </select>
          </div>
        </>
      )}

      {provider === 'local' && (
        <>
          <div className="form-group">
            <label>Pixel Size: {pixelSize}px</label>
            <input
              type="range"
              min="1"
              max="32"
              value={pixelSize}
              onChange={(e) => setPixelSize(parseInt(e.target.value))}
            />
          </div>
          <div className="form-group">
            <label>Dithering Algorithm</label>
            <select value={dither} onChange={(e) => setDither(e.target.value)}>
              {DITHER_OPTIONS.map(opt => (
                <option key={opt.value} value={opt.value}>{opt.label}</option>
              ))}
            </select>
          </div>
        </>
      )}

      <div className="form-group">
        <label>Palette (Optional)</label>
        <select value={palette} onChange={(e) => setPalette(e.target.value)}>
          <option value="">None - {provider === 'gemini' ? 'AI decides colors' : 'Auto quantize'}</option>
          {palettes.map(p => (
            <option key={p.id} value={p.id}>{p.name} ({p.colors.length} colors)</option>
          ))}
        </select>
      </div>

      <div className="form-group">
        <label>Image</label>
        <input type="file" accept="image/*" onChange={handleFileChange} />
      </div>

      <button onClick={handleConvert} disabled={loading || !file}>
        {loading ? 'Converting...' : 'Convert to Pixel Art'}
      </button>

      {error && <div className="error">{error}</div>}

      <div className="images">
        {preview && (
          <div className="image-box">
            <h3>Original</h3>
            <img src={preview} alt="Original" />
          </div>
        )}
        {result && (
          <div className="image-box">
            <h3>Pixel Art</h3>
            <img src={result} alt="Pixel Art" />
            <a href={result} download="pixelart.png" className="download-btn">
              Download
            </a>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
