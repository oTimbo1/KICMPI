import { useEffect, useState } from 'react'
import { getMarkdownText, markdownUrl } from '../api/client.js'

// The translated-Markdown download name: original filename with the
// extension swapped for .md (inner dots kept).
export function markdownNameOf(filename) {
  const m = filename.match(/^(.*)\.[^.]+$/)
  return `${m ? m[1] : filename}.md`
}

// Overlay showing a document's translated Markdown — the complete
// pre-chunking KicMPi-format content (the dataset 'feature' file) — as plain
// text, with a download button. Raw text on purpose: it shows the exact
// stored content, the same convention as the search-result chunk cards.
export default function MarkdownOverlay({ job, onClose }) {
  const [text, setText] = useState(null)
  const [error, setError] = useState(null)
  const mdName = markdownNameOf(job.filename)

  useEffect(() => {
    let cancelled = false
    getMarkdownText(job.job_id)
      .then((t) => {
        if (!cancelled) setText(t)
      })
      .catch((e) => {
        if (!cancelled) setError(e.message)
      })
    return () => {
      cancelled = true
    }
  }, [job.job_id])

  // Close on Escape.
  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={`Markdown van ${job.filename}`}
    >
      <div
        className="flex max-h-[85vh] w-full max-w-3xl flex-col rounded-lg border border-kicmpi-line bg-white shadow-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between gap-4 border-b border-kicmpi-line px-5 py-3">
          <div className="min-w-0">
            <h3 className="truncate text-sm font-bold text-kicmpi-blue sm:text-base">{mdName}</h3>
            <p className="truncate text-xs text-kicmpi-muted">
              Vertaalde markdown (KicMPi-formaat) van {job.filename}
            </p>
          </div>
          <div className="flex shrink-0 items-center gap-2">
            <a
              href={markdownUrl(job.job_id)}
              download={mdName}
              title="Download het markdown-bestand"
              className="rounded-full bg-kicmpi-blue px-4 py-1.5 text-sm font-semibold text-white transition-opacity hover:opacity-90"
            >
              Downloaden
            </a>
            <button
              type="button"
              onClick={onClose}
              title="Sluiten"
              className="rounded-full border border-kicmpi-line px-3 py-1.5 text-sm font-semibold text-kicmpi-slate transition-colors hover:border-kicmpi-blue hover:text-kicmpi-blue"
            >
              Sluiten
            </button>
          </div>
        </div>
        <div className="overflow-y-auto px-5 py-4">
          {error ? (
            <p className="text-sm font-medium text-kicmpi-error">{error}</p>
          ) : text === null ? (
            <p className="text-sm text-kicmpi-slate">Laden…</p>
          ) : (
            <pre className="whitespace-pre-wrap break-words text-sm leading-relaxed text-kicmpi-slate">
              {text}
            </pre>
          )}
        </div>
      </div>
    </div>
  )
}