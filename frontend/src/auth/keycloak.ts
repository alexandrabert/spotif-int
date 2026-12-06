import Keycloak from 'keycloak-js'

/**
 * Client Keycloak de MiNET (OpenID Connect, flux Authorization Code + PKCE).
 * La configuration vient de frontend/.env.local (voir .env.example).
 *
 * Si la config est absente ou si Keycloak ne répond pas, l'application
 * démarre quand même, simplement sans utilisateur connecté.
 */
const config = {
  url: import.meta.env.VITE_KEYCLOAK_URL,
  realm: import.meta.env.VITE_KEYCLOAK_REALM,
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID,
}

export const isKeycloakConfigured = Boolean(config.url && config.realm && config.clientId)

export const keycloak: Keycloak | null = isKeycloakConfigured ? new Keycloak(config) : null

const INIT_TIMEOUT_MS = 5000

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

/**
 * Initialise Keycloak au démarrage de l'app.
 * 'check-sso' : on récupère la session MiNET si elle existe, sans forcer la connexion.
 */
export async function initKeycloak(): Promise<boolean> {
  if (!keycloak) {
    console.warn('Keycloak non configuré (frontend/.env.local) : démarrage sans connexion.')
    return false
  }

  const init = keycloak.init({
    onLoad: 'check-sso',
    pkceMethod: 'S256',
    silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
  })
  const timeout = new Promise<never>((_, reject) =>
    setTimeout(() => reject(new Error('délai dépassé')), INIT_TIMEOUT_MS),
  )

  try {
    return await Promise.race([init, timeout])
  } catch (error) {
    console.error("Keycloak indisponible, l'application démarre sans connexion :", error)
    return false
  }
}

export function isAuthenticated(): boolean {
  return keycloak?.authenticated === true || hasDevAdminSession()
}

/** Retourne un access token valide (rafraîchi si besoin), ou undefined si non connecté. */
export async function getValidToken(): Promise<string | undefined> {
  if (hasDevAdminSession()) return DEV_ADMIN_TOKEN
  if (!keycloak?.authenticated) return undefined
  try {
    await keycloak.updateToken(30)
  } catch {
    // Session expirée côté Keycloak
    keycloak.clearToken()
    return undefined
  }
  return keycloak.token
}
