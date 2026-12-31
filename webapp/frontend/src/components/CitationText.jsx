// Renders summary text with its [bestandsnaam, p. N–M] / [bestandsnaam,
// mm:ss–mm:ss] citations as distinct rounded chips instead of plain
// bracketed text, so a citation is instantly recognisable as a cited
// source rather than part of the summary prose. A bracket may hold
// several citations separated by ";". Anything that does not parse as a
// citation is rendered as plain text (never dropped).
const BRACKET_RE = /\[([^\]]+)\]/g
const LOCATION_RE =
  /^(p\.\s*\d+(?:\s*[–—-]\s*\d+)?|\d{1,2}:\d{2}(?::\d{2})?(?:\s*[–—-]\s*\d{1,2}:\d{2}(?::\d{2})?)?)$/
const FILE_EXT_RE =
  /\.(pdf|mp4|m4v|mov|mkv|webm|avi|mp3|wav|m4a|ogg|flac|png|jpe?g|webp|bmp|gif|tiff?|txt|md)$/i

function parseCitationPart(part, fallbackSource) {
  const trimmed = part.trim()
  const comma = trimmed.indexOf(',')
  if (comma !== -1) {
    const source = trimmed.slice(0, comma).trim()
    const location = trimmed.slice(comma + 1).trim()
    if (FILE_EXT_RE.test(source) && LOCATION_RE.test(location)) {
      return { source, location }
    }
    // Model occasionally writes the placeholder "bestandsnaam" instead of
    // the real filename; in a per-file summary the file is unambiguous.
    if (
      fallbackSource &&
      /^(bestandsnaam|bron)$/i.test(source) &&
      LOCATION_RE.test(location)
    ) {
      return { source: fallbackSource, location }
    }
    return null
  }
  if (FILE_EXT_RE.test(trimmed)) return { source: trimmed, location: null }
  return null
}

function parseSegments(text, fallbackSource) {
  const segments = []
  let lastIndex = 0
  for (const match of text.matchAll(BRACKET_RE)) {
    if (match.index > lastIndex) segments.push({ type: 'text', value: text.slice(lastIndex, match.index) })
    const citations = match[1].split(';').map((p) => parseCitationPart(p, fallbackSource))
    if (citations.length && citations.every(Boolean)) {
      for (const c of citations) segments.push({ type: 'citation', ...c })
    } else {
      segments.push({ type: 'text', value: match[0] })
    }
    lastIndex = match.index + match[0].length
  }
  if (lastIndex < text.length) segments.push({ type: 'text', value: text.slice(lastIndex) })
  return segments
}

export default function CitationText({ text, onCitationClick, fallbackSource }) {
  if (!text) return null
  return (
    <span className="whitespace-pre-wrap">
      {parseSegments(text, fallbackSource).map((seg, i) =>
        seg.type === 'text' ? (
          <span key={i}>{seg.value}</span>
        ) : (
          <CitationChip key={i} {...seg} onClick={onCitationClick} />
        ),
      )}
    </span>
  )
}

function CitationChip({ source, location, onClick }) {
  const label = location ? `${source}, ${location}` : source
  const className =
    'mx-0.5 inline-flex max-w-full items-center rounded-full bg-kicmpi-navy px-2.5 py-0.5 align-baseline text-xs font-bold text-white shadow-sm'
  const inner = (
    <>
      <span className="max-w-[14rem] truncate sm:max-w-xs">{source}</span>
      {location && <span className="ml-1.5 shrink-0 opacity-90">{location}</span>}
    </>
  )
  if (!onClick) {
    return (
      <span className={className} title={label}>
        {inner}
      </span>
    )
  }
  return (
    <button
      type="button"
      onClick={() => onClick(source)}
      title={`${label} — scroll naar dit bestand`}
      className={`${className} transition-opacity hover:opacity-85`}
    >
      {inner}
    </button>
  )
}
