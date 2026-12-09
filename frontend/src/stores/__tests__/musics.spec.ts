import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { musicState } from '@/stores/musics'
import { musique } from '@/__tests__/factories'

const titres = (store: ReturnType<typeof musicState>) => store.queue.map((track) => track.id)

describe('file de lecture', () => {
  let store: ReturnType<typeof musicState>
  const liste = [musique(1), musique(2), musique(3), musique(4)]

  beforeEach(() => {
    setActivePinia(createPinia())
    store = musicState()
  })

  it('lancée depuis une liste, enchaîne sur les musiques suivantes de cette liste', () => {
    store.toggleTrackButton(liste[1]!, liste, 'Catégorie')
    expect(store.currentTrack?.id).toBe(2)
    expect(store.hasPreviousTrack).toBe(true)
    store.playNextTrack()
    expect(store.currentTrack?.id).toBe(3)
    store.playPreviousTrack()
    store.playPreviousTrack()
    expect(store.currentTrack?.id).toBe(1)
    expect(store.hasPreviousTrack).toBe(false)
  })

  it('s’arrête en fin de liste, sauf en « répéter tout »', () => {
    store.toggleTrackButton(liste[3]!, liste, 'Playlist')
    expect(store.hasNextTrack).toBe(false)
    store.cycleRepeat() // tout répéter
    expect(store.hasNextTrack).toBe(true)
    store.playNextTrack()
    expect(store.currentTrack?.id).toBe(1)
  })

  it('une musique isolée ne se mélange pas à la file en cours', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.toggleTrackButton(musique(9))
    expect(titres(store)).toEqual([9])
  })
})

describe('« Lire après »', () => {
  let store: ReturnType<typeof musicState>
  const liste = [musique(1), musique(2), musique(3), musique(4)]

  beforeEach(() => {
    setActivePinia(createPinia())
    store = musicState()
  })

  it('lance la musique tout de suite si rien ne joue', () => {
    store.playAfter(musique(7))
    expect(store.currentTrack?.id).toBe(7)
  })

  it('place la musique juste après celle en cours, sans couper le son', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.playAfter(musique(9))
    expect(store.currentTrack?.id).toBe(1)
    expect(titres(store)).toEqual([1, 9, 2, 3, 4])
    store.playNextTrack()
    expect(store.currentTrack?.id).toBe(9)
  })

  it('déplace une musique déjà plus loin dans la file au lieu de la doubler', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.playAfter(liste[3]!)
    expect(titres(store)).toEqual([1, 4, 2, 3])
  })

  it('ignore la musique en cours', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.playAfter(liste[0]!)
    expect(titres(store)).toEqual([1, 2, 3, 4])
  })

  it('n’est pas effacé quand on met en pause depuis la même liste', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.playAfter(musique(9))
    store.togglePlayButton(liste[0]!, liste, 'Catégorie') // pause depuis la ligne
    expect(store.isPlaying).toBe(false)
    expect(titres(store)).toEqual([1, 9, 2, 3, 4])
  })

  it('est remplacé quand on lance une autre liste', () => {
    store.toggleTrackButton(liste[0]!, liste, 'Catégorie')
    store.playAfter(musique(9))
    const autre = [musique(20), musique(21)]
    store.toggleTrackButton(autre[0]!, autre, 'Playlist')
    expect(titres(store)).toEqual([20, 21])
  })
})
