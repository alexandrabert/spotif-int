import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

export const musicLikeStore = defineStore('musicLike', () => {
    // Liste des IDs likés (Source de vérité pour le remplissage du cœur)
    const likedTrackIds = ref<number[]>([]);

    // Vérifie si un titre est liké
    const isLiked = (trackId: number) => likedTrackIds.value.includes(trackId);

    // Action pour liker / unliker
    const toggleLike = async (track: Musique) => {
        const index = likedTrackIds.value.indexOf(track.id);

        if (index > -1) {
            // 1. État local (UI) : on retire immédiatement pour la réactivité
            likedTrackIds.value.splice(index, 1);
            track.liked--; // On décrémente le compteur sur l'objet passé

            // On previent ici la BDD que le titre est "déliké"
            await fetch(`${apihost}/sons/${track.id}/unlike`, { method: 'POST' });
        } else {
            // 1. État local (UI) : on ajoute immédiatement
            likedTrackIds.value.push(track.id);
            track.liked++; // On incrémente le compteur

            // On prévient ici la base de données que le titre est liké
            await fetch(`${apihost}/sons/${track.id}/like`, { method: 'POST' });
        }
    };

    return {
        likedTrackIds,
        isLiked,
        toggleLike,
    }
})