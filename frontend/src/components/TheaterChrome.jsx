import React, { useEffect } from 'react'

// While someone is watching and reacting, the video is the only thing on screen.
// This draws the greyed-out scrim behind it, a quiet recording cue, and a way out.
export default function TheaterChrome({ active, recording = false, onExit }) {
  useEffect(() => {
    if (!active) return undefined
    const onKey = (e) => {
      if (e.key === 'Escape') onExit?.()
    }
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      document.body.style.overflow = previous
    }
  }, [active, onExit])

  if (!active) return null

  return (
    <>
      <div className="theater-scrim" aria-hidden="true" />
      <div className="theater-bar">
        {recording && (
          <span className="theater-rec">
            <span className="dot" aria-hidden="true" /> Recording
          </span>
        )}
        <button type="button" className="theater-exit" onClick={onExit}>
          Leave full view
        </button>
      </div>
    </>
  )
}
