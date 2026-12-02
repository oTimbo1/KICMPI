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

function stepIndex(job) {
  const steps = STEPS_BY_TYPE[job.type] || STEPS_BY_TYPE.pdf
  const i = steps.findIndex((s) => s.key === job.stage)
  if (i >= 0) return i
  if (job.status === 'stored') return steps.length
  if (job.status === 'queued') return -1
  if (job.status === 'cancelled' || job.status === 'cancelling') return -1
  return 0
}

export default function JobProgress({ job }) {
  if (job.status === 'cancelled' || job.status === 'cancelling') {
    return (
      <div className="mt-2">
        <div className="flex items-center gap-2">
          <span className="inline-flex h-4 w-4 items-center justify-center rounded-full bg-orange-400 text-white">
            <svg viewBox="0 0 20 20" className="h-2.5 w-2.5" fill="currentColor">
              <rect x="5" y="5" width="10" height="10" rx="1" />
            </svg>
          </span>
          <span className="text-[11px] font-semibold text-orange-600">
            {job.status === 'cancelling' ? 'Bezig met annuleren…' : 'Geannuleerd'}
          </span>
        </div>
      </div>
    )
  }
  if (job.status === 'stored') return null // shown as text in the table

  const steps = STEPS_BY_TYPE[job.type] || STEPS_BY_TYPE.pdf
  const active = stepIndex(job)
  if (active < 0) return null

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
          style={{ width: `${job.progress || 0}%` }}
        />
      </div>
      {job.detail && (
        <p className="mt-1 text-[11px] font-medium text-kicmpi-muted">{job.detail}</p>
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
