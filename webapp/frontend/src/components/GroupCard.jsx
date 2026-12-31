import CitationText from './CitationText.jsx'

// One search result = one original file. The header shows rank, group
// score (max chunk score), type, the location span of all its passages,
// and the source file (clickable → original file in a new tab). Expanding
// lists the individual retrieved chunks by *location only* (page range or
// time range, per-chunk score, link to the original file at that exact
// page / timestamp). Chunk text is deliberately never shown here: it is
// behind-the-scenes material, inspectable via the Qdrant dashboard and
// the Taken page.
const TYPE_LABELS = {
  pdf: 'PDF',
  video: 'Video',
  audio: 'Audio',
  image: 'Afbeelding',
  text: 'Tekst',
}

function formatTime(s) {
  if (s === null || s === undefined) return null
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = s % 60
  const mm = String(m).padStart(2, '0')
  const ss = String(sec).padStart(2, '0')
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`
}

function isMedia(type) {
  return type === 'video' || type === 'audio'
}

function locationLabel(chunk, type) {
  if (isMedia(type) && chunk.start !== null && chunk.start !== undefined) {
    return `${formatTime(chunk.start)}–${formatTime(chunk.end)}`
  }
  if (chunk.page !== null && chunk.page !== undefined && chunk.page > 0) {
    return chunk.page_end && chunk.page_end !== chunk.page
      ? `p. ${chunk.page}–${chunk.page_end}`
      : `p. ${chunk.page}`
  }
  return null
}

// Best-effort deep link: the fragment is client-side only (#page= for
// PDFs, #t= for media) and is honoured by most built-in viewers; if a
// viewer ignores it, the file still opens at its start.
function chunkFileUrl(group, chunk) {
  if (!group.doc_id) return null
  const base = `/api/documents/${group.doc_id}/file`
  if (group.type === 'pdf' && chunk.page) return `${base}#page=${chunk.page}`
  if (isMedia(group.type) && chunk.start !== null && chunk.start !== undefined) {
    return `${base}#t=${chunk.start}`
  }
  return base
}

function spanLabel(group) {
  const pages = group.chunks
    .map((c) => c.page)
    .filter((p) => p !== null && p !== undefined && p > 0)
  if (pages.length) {
    const lo = Math.min(...pages)
    const hi = Math.max(...group.chunks.map((c) => c.page_end || c.page).filter((p) => p))
    return lo === hi ? `blz. ${lo}` : `blz. ${lo}–${hi}`
  }
  const starts = group.chunks.map((c) => c.start).filter((s) => s !== null && s !== undefined)
  if (starts.length) {
    const ends = group.chunks.map((c) => c.end).filter((e) => e !== null && e !== undefined)
    return `${formatTime(Math.min(...starts))}–${formatTime(Math.max(...ends))}`
  }
  return null
}

export default function GroupCard({
  group,
  rank,
  expanded,
  onToggle,
  groupSummary,
  groupSummaryLoading,
  onRetryGroupSummary,
}) {
  const pct = Math.round(Math.max(0, Math.min(1, group.score)) * 100)
  const fileUrl = group.doc_id ? `/api/documents/${group.doc_id}/file` : null
  const span = spanLabel(group)
  const passageWord = group.chunk_count === 1 ? 'passage' : 'passages'

  return (
    <article
      id={group.doc_id ? `group-${group.doc_id}` : undefined}
      className="scroll-mt-4 rounded-lg border border-kicmpi-line bg-white shadow-sm"
    >
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 p-4">
        <button
          type="button"
          onClick={onToggle}
          aria-expanded={expanded}
          title={expanded ? 'Resultaat inklappen' : 'Resultaat uitklappen'}
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-kicmpi-line text-kicmpi-slate transition-colors hover:border-kicmpi-blue hover:text-kicmpi-blue"
        >
          <svg
            viewBox="0 0 16 16"
            className={`h-3.5 w-3.5 transition-transform duration-200 ${expanded ? 'rotate-180' : ''}`}
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path d="M4 6l4 4 4-4" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>

        <span className="text-xs font-bold text-kicmpi-muted">#{rank}</span>

        <div className="flex items-center gap-2" title={`Relevantie-score ${group.score.toFixed(2)} (beste passage, cosine)`}>
          <div className="h-2 w-24 overflow-hidden rounded-full bg-kicmpi-line">
            <div className="h-full bg-kicmpi-blue" style={{ width: `${pct}%` }} />
          </div>
          <span className="text-sm font-semibold text-kicmpi-ink">{group.score.toFixed(2)}</span>
        </div>

        {span && (
          <span className="rounded-full bg-kicmpi-navy px-2.5 py-0.5 text-xs font-bold text-white">
            {span}
          </span>
        )}

        {group.type && (
          <span className="rounded-full border border-kicmpi-line bg-kicmpi-stripeA px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-kicmpi-slate">
            {TYPE_LABELS[group.type] || group.type}
          </span>
        )}

        <span className="text-xs font-medium text-kicmpi-muted">
          {group.chunk_count} {passageWord}
        </span>

        {fileUrl ? (
          <a
            href={fileUrl}
            target="_blank"
            rel="noreferrer"
            title="Open het originele bestand in een nieuw tabblad"
            className="max-w-[50%] truncate text-sm font-semibold text-kicmpi-magenta underline-offset-2 hover:underline"
          >
            {group.source}
          </a>
        ) : (
          <span className="max-w-[50%] truncate text-sm font-semibold text-kicmpi-magenta">{group.source}</span>
        )}
      </div>

      {expanded && (
        <>
          {/* Per-file summary ([3]): generated lazily on first expand,
              cached by the parent for the rest of this search. */}
          <div className="border-t border-kicmpi-line px-4 pb-4 pt-3">
            <h4 className="text-sm font-bold text-kicmpi-blue">Samenvatting van dit bestand</h4>
            {groupSummaryLoading ? (
              <p className="mt-2 flex items-center gap-2 text-sm text-kicmpi-slate">
                <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-kicmpi-blue border-t-transparent" />
                Samenvatting genereren…
              </p>
            ) : groupSummary?.status === 'ok' ? (
              <p className="mt-2 text-sm leading-relaxed text-kicmpi-ink">
                <CitationText text={groupSummary.text} fallbackSource={group.source} />
              </p>
            ) : groupSummary ? (
              <div className="mt-2">
                <p className="text-sm text-kicmpi-slate">
                  De samenvatting voor dit bestand kon niet worden gegenereerd
                  {groupSummary.status?.startsWith('error:') &&
                    ` (${String(groupSummary.status).replace(/^error:\s*/, '')})`}
                  .
                </p>
                <button
                  type="button"
                  onClick={onRetryGroupSummary}
                  className="mt-2 rounded-full border border-kicmpi-line px-3 py-1 text-xs font-semibold text-kicmpi-slate transition-colors hover:border-kicmpi-blue hover:text-kicmpi-blue"
                >
                  Opnieuw proberen
                </button>
              </div>
            ) : null}
          </div>
          <ul className="space-y-2 border-t border-kicmpi-line px-4 pb-4 pt-3">
          {group.chunks.map((chunk, i) => {
            const label = locationLabel(chunk, group.type)
            const url = chunkFileUrl(group, chunk)
            return (
              <li key={chunk.chunk_id || i} className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
                <span className="text-xs font-medium text-kicmpi-muted">Passage {i + 1}</span>
                {label && url ? (
                  <a
                    href={url}
                    target="_blank"
                    rel="noreferrer"
                    title="Open het originele bestand op deze plek"
                    className="rounded-full bg-kicmpi-magenta/10 px-2.5 py-0.5 text-xs font-bold text-kicmpi-magenta underline-offset-2 hover:underline"
                  >
                    {label}
                  </a>
                ) : (
                  <span className="rounded-full bg-kicmpi-magenta/10 px-2.5 py-0.5 text-xs font-bold text-kicmpi-magenta">
                    {label || 'geen locatie'}
                  </span>
                )}
                <span className="text-xs text-kicmpi-muted">
                  score {chunk.score.toFixed(2)}
                </span>
              </li>
            )
          })}
          </ul>
        </>
      )}
    </article>
  )
}
