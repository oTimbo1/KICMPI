import { useCallback, useEffect, useRef, useState } from 'react'
import JobProgress from './JobProgress.jsx'
import MarkdownOverlay, { markdownNameOf } from './MarkdownOverlay.jsx'
import { cancelJob, deleteJob, listJobs, uploadDocument } from '../api/client.js'

// Active statuses: still processing → keep polling.
const ACTIVE_STATUSES = ['queued', 'running', 'parsing', 'transcribing', 'describing', 'merging', 'chunking', 'embedding', 'cancelling']

// Terminal statuses: done, can be cancelled or deleted.
const TERMINAL_STATUSES = ['stored', 'error', 'cancelled']

function formatDate(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return '—'
  const p = (x) => String(x).padStart(2, '0')
  return `${p(d.getDate())}-${p(d.getMonth() + 1)}-${d.getFullYear()} ${p(d.getHours())}:${p(d.getMinutes())}`
}

function statusLabel(status) {
  if (status === 'stored') return { cls: 'bg-kicmpi-blue text-white', label: 'Opgeslagen' }
  if (status === 'error') return { cls: 'border border-red-200 bg-red-50 text-kicmpi-error', label: 'Fout' }
  if (status === 'cancelled' || status === 'cancelling')
    return { cls: 'border border-orange-300 bg-orange-50 text-orange-700', label: status === 'cancelling' ? 'Bezig met annuleren' : 'Geannuleerd' }
  return { cls: 'border border-amber-300 bg-amber-100 text-amber-800', label: 'Actief' }
}

export default function JobsView() {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [uploadError, setUploadError] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [language, setLanguage] = useState('nl')
  const [canceling, setCanceling] = useState(null) // job_id being cancelled
  const [deleting, setDeleting] = useState(null) // job_id being deleted
  const [markdownJob, setMarkdownJob] = useState(null) // job whose markdown overlay is open
  const [filter, setFilter] = useState('all') // all | active | completed
  const inputRef = useRef(null)

  const load = useCallback(async () => {
    try {
      setJobs(await listJobs())
      setLoadError(null)
    } catch (e) {
      setLoadError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  // Live progress: poll every 1.5 s while any job is active.
  const hasActive = jobs.some((j) => ACTIVE_STATUSES.includes(j.status))
  useEffect(() => {
    if (!hasActive) return undefined
    const t = setInterval(load, 1500)
    return () => clearInterval(t)
  }, [hasActive, load])

  async function handleFiles(files) {
    const file = files && files[0]
    if (!file) return
    setUploadError(null)
    setUploading(true)
    try {
      await uploadDocument(file, language)
      await load()
    } catch (e) {
      setUploadError(e.message)
    } finally {
      setUploading(false)
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  async function handleCancel(job) {
    setCanceling(job.job_id)
    try {
      await cancelJob(job.job_id)
      await load()
    } catch (e) {
      setUploadError(e.message)
    } finally {
      setCanceling(null)
    }
  }

  async function handleDelete(job) {
    if (!window.confirm(`"${job.filename}" verwijderen, inclusief alle opgeslagen chunks?`)) return
    setDeleting(job.job_id)
    try {
      await deleteJob(job.job_id)
      await load()
    } catch (e) {
      setUploadError(e.message)
    } finally {
      setDeleting(null)
    }
  }

  // Filter jobs based on selected filter
  const filteredJobs = jobs.filter((j) => {
    if (filter === 'all') return true
    if (filter === 'active') return ACTIVE_STATUSES.includes(j.status)
    if (filter === 'completed') return TERMINAL_STATUSES.includes(j.status)
    return true
  })

  // Stats
  const stats = {
    active: jobs.filter((j) => ACTIVE_STATUSES.includes(j.status)).length,
    completed: jobs.filter((j) => TERMINAL_STATUSES.includes(j.status)).length,
    total: jobs.length,
  }

  return (
    <div className="space-y-8">
      <section>
        <h2 className="mb-4 text-2xl font-bold text-kicmpi-blue">Taken</h2>

        {/* Upload dropzone */}
        <div
          role="button"
          tabIndex={0}
          onDragOver={(e) => {
            e.preventDefault()
            setDragOver(true)
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDragOver(false)
            handleFiles(e.dataTransfer.files)
          }}
          onClick={() => inputRef.current && inputRef.current.click()}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') inputRef.current && inputRef.current.click()
          }}
          className={`cursor-pointer rounded-lg border-2 border-dashed px-6 py-10 text-center transition-colors ${
            dragOver
              ? 'border-kicmpi-blue bg-kicmpi-blue/5'
              : 'border-kicmpi-line bg-white hover:border-kicmpi-blue/60'
          }`}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.png,.jpg,.jpeg,.webp,.bmp,.gif,.tiff,.tif,.mp4,.mov,.mkv,.webm,.m4v,.avi,.wav,.mp3,.m4a,.ogg,.flac,.txt,.md"
            className="hidden"
            onChange={(e) => handleFiles(e.target.files)}
          />
          {uploading ? (
            <p className="font-semibold text-kicmpi-slate">Uploaden…</p>
          ) : (
            <>
              <p className="text-kicmpi-slate">
                <span className="font-semibold text-kicmpi-blue">Sleep een bestand hierheen</span> of klik
                om te kiezen
                <span className="mt-1 block text-sm text-kicmpi-muted">
                  PDF · video (mp4/mov/mkv/webm/m4v/avi) · audio (wav/mp3/m4a/ogg/flac) · afbeelding (png/jpg/jpeg/webp/bmp/gif/tiff) · tekst (txt/md) · max. 5 GB (video)
                </span>
              </p>
              <label className="mt-4 inline-flex items-center gap-2 text-sm text-kicmpi-slate">
                Taal van het bestand
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="rounded-full border border-kicmpi-line bg-white px-3 py-1.5"
                  title="Gebruik voor audio/video (ASR + koptekst)"
                >
                  <option value="nl">Nederlands (nl)</option>
                  <option value="en">English (en)</option>
                  <option value="de">Deutsch (de)</option>
                  <option value="fr">Français (fr)</option>
                </select>
              </label>
            </>
          )}
        </div>
        {uploadError && (
          <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-sm font-medium text-kicmpi-error">
            {uploadError}
          </p>
        )}
      </section>

      {/* Stats + Filter */}
      <section className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-kicmpi-stripes px-5 py-4">
        <div className="flex gap-4 text-sm">
          <span className="text-kicmpi-slate">
            <span className="font-semibold text-kicmpi-blue">{stats.active}</span> actief
          </span>
          <span className="text-kicmpi-slate">
            <span className="font-semibold text-green-700">{stats.completed}</span> voltooid
          </span>
          <span className="text-kicmpi-slate">
            Totaal: <span className="font-semibold">{stats.total}</span>
          </span>
        </div>
        <div className="flex gap-1">
          {([
            { key: 'all', label: 'Alle' },
            { key: 'active', label: 'Actief' },
            { key: 'completed', label: 'Voltooid' },
          ]).map((f) => (
            <button
              key={f.key}
              onClick={() => setFilter(f.key)}
              className={`rounded-full px-3 py-1 text-xs font-semibold transition-colors ${
                filter === f.key
                  ? 'bg-kicmpi-blue text-white'
                  : 'border border-kicmpi-line text-kicmpi-slate hover:border-kicmpi-blue/60'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </section>

      {/* Job list */}
      <section className="rounded-lg bg-kicmpi-stripes p-5 sm:p-6">
        {loading ? (
          <p className="text-kicmpi-slate">Laden…</p>
        ) : loadError ? (
          <p className="text-sm font-medium text-kicmpi-error">{loadError}</p>
        ) : filteredJobs.length === 0 ? (
          <div className="py-8 text-center">
            <p className="font-semibold text-kicmpi-slate">
              {filter === 'all' ? 'Nog geen taken' : filter === 'active' ? 'Geen actieve taken' : 'Geen voltooide taken'}
            </p>
            <p className="mt-1 text-sm text-kicmpi-muted">
              {filter === 'active' ? 'Alle taken zijn voltooid.' : 'Sleep een bestand hierboven om een taak te starten.'}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-kicmpi-line text-xs uppercase tracking-wide text-kicmpi-muted">
                  <th className="py-2 pr-4 font-semibold">Bestandsnaam</th>
                  <th className="py-2 pr-4 font-semibold">Gestart</th>
                  <th className="py-2 pr-4 font-semibold">Type</th>
                  <th className="py-2 pr-4 font-semibold">Chunks</th>
                  <th className="py-2 pr-4 font-semibold">Status</th>
                  <th className="py-2" />
                </tr>
              </thead>
              <tbody>
                {filteredJobs.map((j) => (
                  <tr key={j.job_id} className="border-b border-kicmpi-line/70 align-top">
                    <td className="max-w-xs py-3 pr-4">
                      <a
                        href={`/api/documents/${j.job_id}/file`}
                        target="_blank"
                        rel="noreferrer"
                        title="Open het originele bestand in een nieuw tabblad"
                        className="line-clamp-2 font-medium text-kicmpi-ink underline-offset-2 hover:text-kicmpi-blue hover:underline"
                      >
                        {j.filename}
                      </a>
                      {j.status === 'stored' && (
                        <button
                          type="button"
                          onClick={() => setMarkdownJob(j)}
                          title="Bekijk en download de vertaalde markdown"
                          className="mt-1 block max-w-full truncate text-left text-xs font-medium text-kicmpi-muted underline-offset-2 hover:text-kicmpi-blue hover:underline"
                        >
                          {markdownNameOf(j.filename)}
                        </button>
                      )}
                      {ACTIVE_STATUSES.includes(j.status) && (
                        <JobProgress job={j} />
                      )}
                      {j.status === 'error' && (
                        <p className="mt-2 rounded border border-red-200 bg-red-50 px-2.5 py-1.5 text-xs font-medium text-kicmpi-error">
                          {j.error}
                        </p>
                      )}
                      {j.status === 'cancelled' && (
                        <p className="mt-2 text-xs font-medium text-orange-600">
                          Geannuleerd
                        </p>
                      )}
                      {j.status === 'stored' && (
                        <p className="mt-1 text-xs text-kicmpi-muted">
                          Opgeslagen · {j.chunks} chunks{j.detail && j.detail !== 'Opgeslagen' ? ` · ${j.detail}` : ''}
                        </p>
                      )}
                    </td>
                    <td className="whitespace-nowrap py-3 pr-4 text-kicmpi-slate">
                      {formatDate(j.created_at)}
                    </td>
                    <td className="py-3 pr-4 text-kicmpi-slate capitalize">{j.type}</td>
                    <td className="py-3 pr-4 text-kicmpi-slate">{j.chunks || '—'}</td>
                    <td className="whitespace-nowrap py-3 pr-4">
                      <Pill cls={statusLabel(j.status).cls} label={statusLabel(j.status).label} />
                    </td>
                    <td className="py-3 text-right space-x-2">
                      {/* Cancel button: only for active jobs */}
                      {ACTIVE_STATUSES.includes(j.status) && (
                        <button
                          type="button"
                          onClick={() => handleCancel(j)}
                          disabled={canceling === j.job_id}
                          title="Taak annuleren"
                          className="text-orange-500 transition-colors hover:text-orange-700 disabled:opacity-50"
                        >
                          {canceling === j.job_id ? (
                            <SpinnerIcon />
                          ) : (
                            <StopIcon />
                          )}
                        </button>
                      )}
                      {/* Delete button: only for terminal jobs */}
                      {TERMINAL_STATUSES.includes(j.status) && (
                        <button
                          type="button"
                          onClick={() => handleDelete(j)}
                          disabled={deleting === j.job_id}
                          title="Taak verwijderen"
                          className="text-kicmpi-muted transition-colors hover:text-kicmpi-error disabled:opacity-50"
                        >
                          {deleting === j.job_id ? <SpinnerIcon /> : <TrashIcon />}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {markdownJob && (
        <MarkdownOverlay job={markdownJob} onClose={() => setMarkdownJob(null)} />
      )}
    </div>
  )
}

function Pill({ cls, label }) {
  return <span className={`inline-block rounded-full px-3 py-1 text-xs font-semibold ${cls}`}>{label}</span>
}

function TrashIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.5">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M3 5h14M8 5V4a1 1 0 011-1h2a1 1 0 011 1v1m3 0v11a1 1 0 01-1 1H6a1 1 0 01-1-1V5m3 4v5m4-5v5"
      />
    </svg>
  )
}

function StopIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5" fill="currentColor">
      <rect x="4" y="4" width="12" height="12" rx="2" />
    </svg>
  )
}

function SpinnerIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5 animate-spin" fill="none" stroke="currentColor" strokeWidth="2">
      <circle cx="10" cy="10" r="7" strokeDasharray="44" strokeDashoffset="11" />
    </svg>
  )
}
