import { getValidToken } from '@/auth/keycloak'

const apihost: string = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

/**
 * fetch() vers l'API qui ajoute automatiquement le token Keycloak
 * (header Authorization) quand l'utilisateur est connecté.
 * `path` commence par "/", ex: apiFetch('/users/current')
 */
async function apiFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers)
  const token = await getValidToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  return fetch(`${apihost}${path}`, { ...init, headers })
}

export { apihost, apiFetch }

/**
 * URL utilisable dans <img src> / <audio src> pour un média renvoyé par l'API.
 * - "media/uploads/covers/x.webp" ou "/media/..." → servi par le backend
 * - "https://..."                                 → tel quel
 * - "/logos/bde.png"                              → fichier du frontend (public/)
 */
function mediaUrl(path: string | null | undefined): string | undefined {
  if (!path) return undefined
  if (/^https?:\/\//i.test(path)) return path
  const cleaned = path.replace(/^\/+/, '')
  if (cleaned.startsWith('media/')) return `${apihost}/${cleaned}`
  return path
}

export { mediaUrl }
