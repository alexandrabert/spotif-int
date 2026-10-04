import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { User } from '@/types'
import { apihost } from '@/utils/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)

  async function fetchProfile() {
    const res = await fetch(`${apihost}/users/current`)
    user.value = await res.json()
  }

  return { user, fetchProfile }
})