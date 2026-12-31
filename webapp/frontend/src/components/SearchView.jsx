import { useEffect, useState } from 'react'
import GroupCard from './GroupCard.jsx'
import SummaryPanel from './SummaryPanel.jsx'
import { groupSummary, listJobs, search } from '../api/client.js'

export default function SearchView() {
  const [query, setQuery] = useState('')
  const [docFilter, setDocFilter] = useState('')
  const [jobs, setJobs] = useState([])
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [expandedDocId, setExpandedDocId] = useState(null)
  const [groupSummaries, setGroupSummaries] = useState({}) // doc_id → SummaryOut
  const [loadingGroupSummary, setLoadingGroupSummary] = useState(null) // doc_id | null

  // Keep the document filter current (refresh after each search so newly
  // ingested jobs show up).
  useEffect(() => {
    listJobs().then(setJobs).catch(() => {})
  }, [results])

  async function runSearch(e) {
    if (e) e.preventDefault()
    const q = query.trim()
    if (!q || loading) return
    setLoading(true)
    setError(null)
    setResults(null)
    setExpandedDocId(null)
    setGroupSummaries({})
    setLoadingGroupSummary(null)
    try {
      setResults(await search({ query: q, doc_id: docFilter || null }))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // Per-file summary ([3]): fetch once per file per search, cache in state.
  async function ensureGroupSummary(group, q, force = false) {
    if (!group?.doc_id || loadingGroupSummary === group.doc_id) return
    if (!force && groupSummaries[group.doc_id]) return
    setLoadingGroupSummary(group.doc_id)
    try {
      const res = await groupSummary({ query: q, doc_id: group.doc_id })
      setGroupSummaries((prev) => ({ ...prev, [group.doc_id]: res.summary }))
    } catch (err) {
      setGroupSummaries((prev) => ({
        ...prev,
        [group.doc_id]: { status: `error: ${err.message}`, model: null, text: null },
      }))
    } finally {
      setLoadingGroupSummary(null)
    }
  }

  function handleToggleGroup(group) {
    const expanding = expandedDocId !== group.doc_id
    setExpandedDocId(expanding ? group.doc_id : null)
    if (expanding) ensureGroupSummary(group, results?.query)
  }

  // Citation chip in the global summary → open (and expand) that file.
  function handleCitationClick(source) {
    const group = results?.groups.find(
      (g) => g.source === source || g.source.toLowerCase() === source.toLowerCase(),
    )
    if (!group) return
    if (expandedDocId !== group.doc_id) {
      setExpandedDocId(group.doc_id)
      ensureGroupSummary(group, results.query)
    }
    setTimeout(() => {
      document.getElementById(`group-${group.doc_id}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }, 50)
  }

  return (
    <div className="space-y-8">
      <section>
        <h2 className="mb-4 text-2xl font-bold text-kicmpi-blue">Zoeken</h2>
        <form onSubmit={runSearch} className="flex flex-col gap-3 sm:flex-row">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Stel een vraag in het Nederlands, bijv. 'Hoe werkt het voorbeeldproject?'"
            className="input-pill flex-1 text-base"
          />
          <button type="submit" className="btn-primary" disabled={loading || !query.trim()}>
            {loading ? 'Zoeken…' : 'Zoeken'}
          </button>
        </form>
        <div className="mt-3 flex flex-wrap items-center gap-4 text-sm">
          <label className="flex items-center gap-2 text-kicmpi-slate">
            Bestand
            <select
              value={docFilter}
              onChange={(e) => setDocFilter(e.target.value)}
              className="max-w-xs rounded-full border border-kicmpi-line bg-white px-3 py-1.5"
            >
              <option value="">Alles</option>
              {jobs.map((j) => (
                <option key={j.job_id} value={j.job_id}>
                  {j.filename}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      <section className="rounded-lg bg-kicmpi-stripes p-5 sm:p-6">
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-kicmpi-error">
            Zoeken mislukt: {error}
          </div>
        )}

        {!results && !loading && !error && (
          <div className="py-10 text-center">
            <p className="font-semibold text-kicmpi-slate">Nog geen zoekopdracht uitgevoerd</p>
            <p className="mt-1 text-sm text-kicmpi-muted">Typ een vraag en klik op Zoeken.</p>
          </div>
        )}

        {loading && (
          <div className="flex items-center justify-center gap-2 py-10 text-kicmpi-slate">
            <span className="inline-block h-6 w-6 animate-spin rounded-full border-2 border-kicmpi-blue border-t-transparent" />
            Zoeken + samenvatten…
          </div>
        )}

        {results && !loading && (
          <>
            <p className="text-sm font-semibold text-kicmpi-slate">
              {results.groups.length === 0
                ? 'Geen relevante bestanden gevonden. Probeer een andere vraag.'
                : `${results.groups.length} bestanden gevonden (${results.groups.reduce((n, g) => n + g.chunk_count, 0)} passages) in ${results.took_ms} ms`}
            </p>
            {/* Summary first — it is based on the file-groups listed below it */}
            <SummaryPanel summary={results.summary} onCitationClick={handleCitationClick} />
            <div className="mt-4 space-y-4">
              {results.groups.map((g, i) => (
                <GroupCard
                  key={g.doc_id || i}
                  group={g}
                  rank={i + 1}
                  expanded={expandedDocId === g.doc_id}
                  onToggle={() => handleToggleGroup(g)}
                  groupSummary={groupSummaries[g.doc_id] || null}
                  groupSummaryLoading={loadingGroupSummary === g.doc_id}
                  onRetryGroupSummary={() => ensureGroupSummary(g, results.query, true)}
                />
              ))}
            </div>
          </>
        )}
      </section>
    </div>
  )
}
