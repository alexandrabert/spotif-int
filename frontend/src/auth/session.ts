/**
 * Session MiNET (Keycloak), gérée par le backend.
 *
 * Le client Keycloak « spotifint » est confidentiel : c'est le backend qui parle
 * à Keycloak (voir backend/api/auth.py). Le refresh token est dans un cookie
 * HttpOnly (illisible ici) ; on demande à /auth/refresh un access token de courte
 * durée, gardé UNIQUEMENT en mémoire (ni localStorage, ni URL).
 */

// Même adresse que le site : /api est servi par nginx (prod) ou le proxy Vite (dev)
const apihost: string = import.meta.env.VITE_API_URL ?? '/api'

let accessToken: string | undefined
let expiresAt = 0 // timestamp (ms)
let pendingRefresh: Promise<boolean> | null = null

const REFRESH_MARGIN_MS = 30_000 // on renouvelle 30 s avant l'expiration
const REFRESH_TIMEOUT_MS = 8000

// --- ACCÈS ADMIN TEMPORAIRE (développement uniquement) ---
// Actif seulement avec `npm run dev` ET VITE_DEV_ADMIN_TOKEN dans .env.local.
// Le backend ne l'accepte que depuis la machine locale. À retirer quand Keycloak marche.
const DEV_ADMIN_TOKEN = import.meta.env.DEV ? import.meta.env.VITE_DEV_ADMIN_TOKEN : undefined
const DEV_SESSION_KEY = 'spotifint-dev-admin'

export const isDevAdminAvailable = Boolean(DEV_ADMIN_TOKEN)

function hasDevAdminSession(): boolean {
  return isDevAdminAvailable && sessionStorage.getItem(DEV_SESSION_KEY) === '1'
}

export function startDevAdminSession() {
  if (isDevAdminAvailable) sessionStorage.setItem(DEV_SESSION_KEY, '1')
}

export function endDevAdminSession(): boolean {
  const wasActive = hasDevAdminSession()
  sessionStorage.removeItem(DEV_SESSION_KEY)
  return wasActive
}

/** Demande un access token neuf au backend (grâce au cookie). Un seul appel à la fois. */
function refreshAccessToken(): Promise<boolean> {
  if (pendingRefresh) return pendingRefresh
  pendingRefresh = (async () => {
    try {
      const res = await fetch(`${apihost}/auth/refresh`, {
        method: 'POST',
        credentials: 'same-origin',
        signal: AbortSignal.timeout(REFRESH_TIMEOUT_MS),
      })
      if (!res.ok) {
        clearSession()
        return false
      }
      const data: { access_token: string; expires_in: number } = await res.json()
      accessToken = data.access_token
      expiresAt = Date.now() + data.expires_in * 1000
      return true
    } catch (error) {
      console.error('Session MiNET indisponible :', error)
      clearSession()
      return false
    } finally {
      pendingRefresh = null
    }
  })()
  return pendingRefresh
}

function clearSession() {
  accessToken = undefined
  expiresAt = 0
}

/**
 * Au démarrage de l'app : récupère la session MiNET si elle existe
 * (sans forcer la connexion). Retourne true si l'utilisateur est connecté.
 */
export async function initSession(): Promise<boolean> {
  if (hasDevAdminSession()) return true
  return refreshAccessToken()
}

export function isAuthenticated(): boolean {
  return accessToken !== undefined || hasDevAdminSession()
}

/** Retourne un access token valide (renouvelé si besoin), ou undefined si non connecté. */
export async function getValidToken(): Promise<string | undefined> {
  if (hasDevAdminSession()) return DEV_ADMIN_TOKEN
  if (!accessToken) return undefined
  if (Date.now() > expiresAt - REFRESH_MARGIN_MS) await refreshAccessToken()
  return accessToken
}

/** Marque posée avant de partir vers MiNET : au retour, le logo d'accueil n'est pas rejoué. */
export const LOGIN_RETURN_KEY = 'spotifint-retour-connexion'

/** Redirige vers la page de connexion MiNET (via le backend). */
export function redirectToLogin(redirectPath = '/accueil') {
  sessionStorage.setItem(LOGIN_RETURN_KEY, '1')
  window.location.href = `${apihost}/auth/login?redirect=${encodeURIComponent(redirectPath)}`
}

/** Ferme la session MiNET (côté Keycloak) et oublie le token. */
export async function endSession() {
  clearSession()
  try {
    await fetch(`${apihost}/auth/logout`, { method: 'POST', credentials: 'same-origin' })
  } catch (error) {
    console.error('Déconnexion MiNET impossible :', error)
  }
}

export { apihost }
