import { StatutMusique, type Musique } from '@/types'

/** Musique minimale pour les tests. */
export function musique(id: number, titre = `Musique ${id}`): Musique {
  return {
    id,
    titre,
    organisation_id: 1,
    audio_url: `media/uploads/audio/${id}.mp3`,
    lien_ext: null,
    cover: null,
    status: StatutMusique.VALIDEE,
    uploader_id: 1,
    liked: 0,
    vues: 0,
    date_creation: '2026-12-01T10:00:00Z',
    date_suppression: null,
  }
}
