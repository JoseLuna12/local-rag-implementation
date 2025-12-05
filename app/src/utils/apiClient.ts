/**
 * Unified API Client Utility
 * Handles URL construction and common fetch operations.
 */

// Helper to construct robust URLs relative to the current origin or absolute
export const createUrl = (endpoint: string, baseUrl: string = ''): URL => {
  const cleanBase = baseUrl.replace(/\/+$/, '')
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`
  
  // If base is empty and endpoint is relative, handle nicely
  const fullPath = cleanBase ? `${cleanBase}${cleanEndpoint}` : cleanEndpoint
  
  // Resolves against window.location.origin (e.g. http://localhost:4173)
  return new URL(fullPath, window.location.origin)
}

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
    this.name = 'ApiError'
  }
}

const handleResponse = async <T>(response: Response): Promise<T> => {
  if (!response.ok) {
    throw new ApiError(`Request failed: ${response.statusText}`, response.status)
  }
  // Handle 204 No Content
  if (response.status === 204) {
    return null as T
  }
  return response.json()
}

export const apiClient = {
  get: async <T>(url: URL | string, headers: HeadersInit = {}): Promise<T> => {
    const response = await fetch(url, {
      method: 'GET',
      headers: { Accept: 'application/json', ...headers },
    })
    return handleResponse<T>(response)
  },

  post: async <T>(url: URL | string, body: unknown, headers: HeadersInit = {}): Promise<T> => {
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        ...headers,
      },
      body: JSON.stringify(body),
    })
    return handleResponse<T>(response)
  },

  delete: async (url: URL | string): Promise<void> => {
    const response = await fetch(url, {
      method: 'DELETE',
      headers: { Accept: 'application/json' },
    })
    if (!response.ok) {
      throw new ApiError(`Delete failed: ${response.statusText}`, response.status)
    }
  },
}
