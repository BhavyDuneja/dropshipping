const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface RequestOptions extends RequestInit {
  params?: Record<string, string>
}

export async function api<T>(
  endpoint: string,
  options: RequestOptions = {}
): Promise<T> {
  const { params, ...fetchOptions } = options

  let url = `${API_BASE}${endpoint}`

  if (params) {
    const searchParams = new URLSearchParams(params)
    url += `?${searchParams.toString()}`
  }

  const response = await fetch(url, {
    ...fetchOptions,
    headers: {
      'Content-Type': 'application/json',
      ...fetchOptions.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || `API Error: ${response.status}`)
  }

  return response.json()
}

// Lead APIs
export const leadsApi = {
  list: (params?: Record<string, string>) =>
    api('/api/leads', { params }),

  get: (id: string) =>
    api(`/api/leads/${id}`),

  create: (data: any) =>
    api('/api/leads', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: string, data: any) =>
    api(`/api/leads/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  delete: (id: string) =>
    api(`/api/leads/${id}`, { method: 'DELETE' }),

  import: (data: any) =>
    api('/api/leads/import', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
}

// Campaign APIs
export const campaignsApi = {
  list: (params?: Record<string, string>) =>
    api('/api/campaigns', { params }),

  get: (id: string) =>
    api(`/api/campaigns/${id}`),

  create: (data: any) =>
    api('/api/campaigns', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: string, data: any) =>
    api(`/api/campaigns/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  start: (id: string) =>
    api(`/api/campaigns/${id}/start`, { method: 'POST' }),

  pause: (id: string) =>
    api(`/api/campaigns/${id}/pause`, { method: 'POST' }),
}

// Call APIs
export const callsApi = {
  list: (params?: Record<string, string>) =>
    api('/api/calls', { params }),

  get: (id: string) =>
    api(`/api/calls/${id}`),

  getRecording: (id: string) =>
    api(`/api/calls/${id}/recording`),

  getTranscript: (id: string) =>
    api(`/api/calls/${id}/transcript`),
}

// Analytics APIs
export const analyticsApi = {
  overview: () =>
    api('/api/analytics/overview'),

  calls: (params?: Record<string, string>) =>
    api('/api/analytics/calls', { params }),

  conversions: (params?: Record<string, string>) =>
    api('/api/analytics/conversions', { params }),

  peakHours: () =>
    api('/api/analytics/peak-hours'),
}
