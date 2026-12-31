// Thin fetch wrapper for /api/* — all requests in the app go through here.
const BASE = '/api'

async function request(path, { method = 'GET', body, isForm = false } = {}) {
  const headers = {}
  let payload
  if (isForm) {
    payload = body // FormData — the browser sets the multipart content type
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }

  let res
  try {
    res = await fetch(BASE + path, { method, headers, body: payload })
  } catch {
    throw new Error('Backend niet bereikbaar (is de app gestart?)')
  }

  let data = null
  try {
    data = await res.json()
  } catch {
    /* non-JSON response */
  }

  if (!res.ok) {
    const detail = data && (data.detail || data.error)
    throw new Error(typeof detail === 'string' ? detail : `Fout ${res.status}`)
  }
  return data
}

export const getHealth = () => request('/health')

export const listDocuments = () => request('/documents')
export const getDocument = (id) => request(`/documents/${id}`)
export const uploadDocument = (file, language = 'nl') => {
  const form = new FormData()
  form.append('file', file)
  form.append('language', language)
  return request('/documents', { method: 'POST', body: form, isForm: true })
}
export const cancelDocument = (id) => request(`/documents/${id}/cancel`, { method: 'POST' })
export const deleteDocument = (id) => request(`/documents/${id}`, { method: 'DELETE' })

// Translated Markdown of a document — the full pre-chunking KicMPi-format
// content (the dataset 'feature' file). Served as an attachment named after
// the original file; the overlay fetches the raw text, the download button
// uses the URL directly.
export const markdownUrl = (id) => `${BASE}/documents/${id}/markdown`
export const getMarkdownText = async (id) => {
  let res
  try {
    res = await fetch(markdownUrl(id))
  } catch {
    throw new Error('Backend niet bereikbaar (is de app gestart?)')
  }
  if (!res.ok) {
    let detail = null
    try {
      detail = (await res.json()).detail
    } catch {
      /* non-JSON response */
    }
    throw new Error(typeof detail === 'string' ? detail : `Fout ${res.status}`)
  }
  return res.text()
}

export const listJobs = () => request('/jobs')
export const cancelJob = (id) => request(`/jobs/${id}/cancel`, { method: 'POST' })
export const deleteJob = (id) => request(`/jobs/${id}`, { method: 'DELETE' })

// Retrieval depth is fixed server-side — no top-k choice for the user.
export const search = ({ query, doc_id = null }) =>
  request('/search', { method: 'POST', body: { query, doc_id } })

// Per-file summary, generated lazily when a search result is expanded.
export const groupSummary = ({ query, doc_id }) =>
  request('/search/group-summary', { method: 'POST', body: { query, doc_id } })

export const getStatus = () => request('/status')

export const getSettings = () => request('/settings')
export const saveSettings = (body) => request('/settings', { method: 'PUT', body })

export const probeUrl = (url) => request('/probe', { method: 'POST', body: { url } })
