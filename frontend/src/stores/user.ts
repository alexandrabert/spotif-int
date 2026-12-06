import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { User } from '@/types'
import { apiFetch } from '@/utils/api'
import {
  keycloak,
  isAuthenticated as hasKeycloakSession,
  startDevAdminSession,
  endDevAdminSession,
} from '@/auth/keycloak'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)

  const isAuthenticated = computed(() => user.value !== null)
  const isAdmin = computed(() => user.value?.admin === true)

  /** Charge le profil depuis l'API (le backend crée le compte au premier login). */
  async function fetchProfile() {
    if (!hasKeycloakSession()) {
      user.value = null
      return
    }
    try {
      const res = await apiFetch('/users/current')
      user.value = res.ok ? await res.json() : null
    } catch (error) {
      console.error('Impossible de charger le profil :', error)
      user.value = null
    }
  }

  /** Redirige vers la page de connexion MiNET. */
  function login(redirectPath = '/accueil') {
    if (!keycloak) {
      alert("La connexion MiNET n'est pas encore configurée (frontend/.env.local).")
      return
    }
    return keycloak.login({ redirectUri: `${window.location.origin}${redirectPath}` })
  }

  /** Accès admin temporaire (dev uniquement, voir auth/keycloak.ts). */
  async function loginAsDevAdmin() {
    startDevAdminSession()
    await fetchProfile()
    if (!isAuthenticated.value) endDevAdminSession() // jeton refusé par le backend
    return isAuthenticated.value
  }

  function logout() {
    user.value = null
    if (endDevAdminSession()) {
      window.location.href = '/login'
      return
    }
    return keycloak?.logout({ redirectUri: `${window.location.origin}/login` })
  }

  /** Droit à l'effacement : supprime le compte Spotif'INT et toutes ses données. */
  async function deleteAccount() {
    const res = await apiFetch('/users/me', { method: 'DELETE' })
    if (!res.ok) throw new Error(`Suppression impossible (${res.status})`)
    return logout()
  }

  return { user, isAuthenticated, isAdmin, fetchProfile, login, loginAsDevAdmin, logout, deleteAccount }
})
