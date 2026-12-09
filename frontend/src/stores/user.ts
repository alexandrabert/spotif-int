import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { User } from '@/types'
import { apiFetch } from '@/utils/api'
import { musicLikeStore } from './likes'
import {
  isAuthenticated as hasSession,
  redirectToLogin,
  endSession,
  startDevAdminSession,
  endDevAdminSession,
} from '@/auth/session'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)

  const isAuthenticated = computed(() => user.value !== null)
  const isAdmin = computed(() => user.value?.admin === true)
  /** Nom affiché (« Coucou … », profil) : prénom et nom, sinon l'identifiant MiNET */
  const displayName = computed(() => {
    if (!user.value) return ''
    return [user.value.prenom, user.value.nom].filter(Boolean).join(' ') || user.value.username_minet
  })

  /** Charge le profil depuis l'API (le backend crée le compte au premier login). */
  async function fetchProfile() {
    if (!hasSession()) {
      user.value = null
      return
    }
    try {
      const res = await apiFetch('/users/current')
      user.value = res.ok ? await res.json() : null
      if (user.value) await musicLikeStore().load()
    } catch (error) {
      console.error('Impossible de charger le profil :', error)
      user.value = null
    }
  }

  /** Redirige vers la page de connexion MiNET. */
  function login(redirectPath = '/accueil') {
    redirectToLogin(redirectPath)
  }

  /** Accès admin temporaire (dev uniquement, voir auth/session.ts). */
  async function loginAsDevAdmin() {
    startDevAdminSession()
    await fetchProfile()
    if (!isAuthenticated.value) endDevAdminSession() // jeton refusé par le backend
    return isAuthenticated.value
  }

  async function logout() {
    user.value = null
    if (!endDevAdminSession()) await endSession()
    window.location.href = '/login'
  }

  /** Droit à l'effacement : supprime le compte Spotif'INT et toutes ses données. */
  async function deleteAccount() {
    const res = await apiFetch('/users/me', { method: 'DELETE' })
    if (!res.ok) throw new Error(`Suppression impossible (${res.status})`)
    return logout()
  }

  return { user, isAuthenticated, isAdmin, displayName, fetchProfile, login, loginAsDevAdmin, logout, deleteAccount }
})
