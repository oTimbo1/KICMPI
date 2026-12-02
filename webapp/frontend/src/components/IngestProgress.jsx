// v2 live pipeline progress — step list derived from the job's type
// (PLAN §5.4): parsing → transcribing → describing → merging → chunking →
// embedding → stored, with the live `detail` line (e.g. "frames: 34/72").
const STEPS_BY_TYPE = {
  pdf: [
    { key: 'parsing', label: 'Lezen' },
    { key: 'chunking', label: 'Chunken' },
    { key: 'embedding', label: 'Embedden' },
    { key: 'stored', label: 'Opgeslagen' },
  ],
  image: [
    { key: 'parsing', label: 'Lezen' },
    { key: 'chunking', label: 'Chunken' },
    { key: 'embedding', label: 'Embedden' },
    { key: 'stored', label: 'Opgeslagen' },
  ],
  text: [
    { key: 'parsing', label: 'Lezen' },
    { key: 'chunking', label: 'Chunken' },
    { key: 'embedding', label: 'Embedden' },
    { key: 'stored', label: 'Opgeslagen' },
  ],
  audio: [
    { key: 'parsing', label: 'Extraheren' },
    { key: 'transcribing', label: 'Transcriptie' },
    { key: 'chunking', label: 'Chunken' },
    { key: 'embedding', label: 'Embedden' },
    { key: 'stored', label: 'Opgeslagen' },
  ],
  video: [
    { key: 'parsing', label: 'Media prep' },
    { key: 'transcribing', label: 'Transcriptie' },
    { key: 'describing', label: 'Beschrijven' },
    { key: 'merging', label: 'Merge' },
    { key: 'chunking', label: 'Chunken' },
    { key: 'embedding', label: 'Embedden' },
    { key: 'stored', label: 'Opgeslagen' },
  ],
}

function stepIndex(doc) {
  const steps = STEPS_BY_TYPE[doc.type] || STEPS_BY_TYPE.pdf
  const i = steps.findIndex((s) => s.key === doc.stage)
  if (i >= 0) return i
  if (doc.status === 'stored') return steps.length
  if (doc.status === 'queued') return -1
  if (doc.status === 'cancelled' || doc.status === 'cancelling') return -2
  return 0
}

export default function IngestProgress({ doc }) {
  if (doc.status === 'cancelled' || doc.status === 'cancelling') {
    return (
      <p className="mt-2 rounded border border-orange-200 bg-orange-50 px-2.5 py-1.5 text-xs font-medium text-orange-700">
        {doc.status === 'cancelling' ? 'Bezig met annuleren…' : 'Geannuleerd'}
      </p>
    )
  }
  if (doc.status === 'error') {
    return (
      <p className="mt-2 rounded border border-red-200 bg-red-50 px-2.5 py-1.5 text-xs font-medium text-kicmpi-error">
        {doc.error}
      </p>
    )
  }
  if (doc.status === 'stored') {
    return (
      <p className="mt-1 text-xs text-kicmpi-muted">
        Opgeslagen · {doc.chunks} chunks{doc.detail && doc.detail !== 'Opgeslagen' ? ` · ${doc.detail}` : ''}
      </p>
    )
  }

  const steps = STEPS_BY_TYPE[doc.type] || STEPS_BY_TYPE.pdf
  const active = stepIndex(doc)
  if (active < 0) return null // queued or cancelled

  return (
    <div className="mt-2" title="RAG-pijplijn in actie">
      <div className="flex flex-wrap items-center gap-x-1 gap-y-1">
        {steps.map((step, i) => (
          <span key={step.key} className="flex items-center gap-1">
            <StepDot done={i < active} current={i === active} />
            <span
              className={`text-[11px] ${
                i < active
                  ? 'text-kicmpi-slate'
                  : i === active
                    ? 'font-semibold text-kicmpi-blue'
                    : 'text-kicmpi-muted'
              }`}
            >
              {step.label}
            </span>
            {i < steps.length - 1 && <span className="mx-0.5 text-[10px] text-kicmpi-muted">→</span>}
          </span>
        ))}
      </div>
      <div className="mt-1.5 h-1.5 w-full max-w-xs overflow-hidden rounded-full bg-kicmpi-line">
        <div
          className="h-full bg-kicmpi-blue transition-all duration-500"
          style={{ width: `${doc.progress || 0}%` }}
        />
      </div>
      {doc.detail && (
        <p className="mt-1 text-[11px] font-medium text-kicmpi-muted">{doc.detail}</p>
      )}
    </div>
  )
}

function StepDot({ done, current }) {
  if (done) {
    return (
      <span className="inline-flex h-4 w-4 items-center justify-center rounded-full bg-kicmpi-blue text-white">
        <svg viewBox="0 0 12 12" className="h-2.5 w-2.5" fill="none" stroke="currentColor" strokeWidth="2">
          <path d="M2 6l3 3 5-6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </span>
    )
  }
  if (current) {
    return <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-kicmpi-blue border-t-transparent" />
  }
  return <span className="inline-block h-4 w-4 rounded-full border-2 border-kicmpi-line" />
}
