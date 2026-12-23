import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { musicState } from '@/stores/musics'
import { useAuthStore } from '@/stores/user'
import { musique } from '@/__tests__/factories'
import type { User } from '@/types'

const calls: string[] = []
vi.mock('@/utils/api', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/utils/api')>()),
  apiFetch: vi.fn(async (path: string) => {
    calls.push(path)
    const body = path.endsWith('/fin') ? { comptee: true, vues: 8 } : { ticket: 'ticket-1' }
    return new Response(JSON.stringify(body), { status: 200 })
  }),
}))

const flush = () => new Promise((resolve) => setTimeout(resolve))

// Le store crée son propre élément audio : on le récupère à sa création
const RealAudio = window.Audio
let lastAudio: HTMLAudioElement
vi.stubGlobal('Audio', function () {
  lastAudio = new RealAudio()
  return lastAudio
})

describe('vues', () => {
  let store: ReturnType<typeof musicState>
  let audio: HTMLAudioElement
  const liste = [musique(1), musique(2)]

  beforeEach(() => {
    calls.length = 0
    setActivePinia(createPinia())
    store = musicState()
    useAuthStore().user = { id: 1 } as User
    audio = lastAudio
    liste.forEach((track) => (track.vues = 0))
  })

  it("ticket au début de la lecture, vue envoyée à la fin et compteur mis à jour", async () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    expect(calls).toEqual([]) // rien tant que le son n'a pas vraiment démarré
    audio.onplaying?.(new Event('playing'))
    await flush()
    expect(calls).toEqual(['/sons/1/ecoute'])

    audio.onended?.(new Event('ended'))
    await flush()
    expect(calls).toEqual(['/sons/1/ecoute', '/sons/1/ecoute/ticket-1/fin'])
    expect(liste[0]!.vues).toBe(8)
  })

  it("passer à la musique suivante avant la fin : pas de vue", async () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    audio.onplaying?.(new Event('playing'))
    store.playNextTrack()
    audio.onended?.(new Event('ended')) // fin de la 2e, jamais démarrée pour le serveur
    await flush()
    expect(calls).toEqual(['/sons/1/ecoute'])
  })

  it('reprendre après une pause ne redemande pas de ticket', async () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    audio.onplaying?.(new Event('playing'))
    audio.onplaying?.(new Event('playing'))
    await flush()
    expect(calls).toEqual(['/sons/1/ecoute'])
  })

  it('sans compte : aucune requête', async () => {
    useAuthStore().user = null
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    audio.onplaying?.(new Event('playing'))
    audio.onended?.(new Event('ended'))
    await flush()
    expect(calls).toEqual([])
  })

  it('la durée affichée vient du serveur', () => {
    store.toggleTrackButton({ ...liste[0]!, duree: 183.5 }, undefined)
    expect(store.duration).toBe(183.5)
  })
})
