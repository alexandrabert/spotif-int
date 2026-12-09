/**
 * Logo à l'ouverture de l'application (2 s).
 * - Ouverture sur la page de connexion : c'est elle qui joue l'animation
 *   (le logo remonte ensuite pour laisser la place aux boutons).
 * - Ailleurs : écran plein avec le logo (SplashScreen), puis la page.
 * - Jamais au retour de la connexion MiNET.
 */
import { LOGIN_RETURN_KEY } from '@/auth/session'

export const INTRO_MS = 2000

const backFromLogin = sessionStorage.getItem(LOGIN_RETURN_KEY) === '1'
sessionStorage.removeItem(LOGIN_RETURN_KEY)

const openedOnLogin = ['/', '/login'].includes(window.location.pathname)
let loginIntroAvailable = !backFromLogin && openedOnLogin

/** L'écran plein « logo » doit-il s'afficher à l'ouverture ? */
export function shouldShowSplash(isAuthenticated: boolean): boolean {
  if (backFromLogin) return false
  // Ouverture sur la connexion sans être connecté : la page de connexion s'en charge
  if (openedOnLogin && !isAuthenticated) return false
  return true
}

/** La page de connexion joue l'animation une seule fois, à l'ouverture de l'app. */
export function takeLoginIntro(): boolean {
  const play = loginIntroAvailable
  loginIntroAvailable = false
  return play
}
