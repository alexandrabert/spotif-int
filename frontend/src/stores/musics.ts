import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

export const musicState = defineStore('musicstate', () => {
    // --- ÉTAT AUDIO ---
    const audio = new Audio()
    const isPlaying = ref<boolean>(false)
    const currentTrack = ref<Musique>()
    
    // Nouveaux états pour la barre de progression (MM:SS)
    const currentTime = ref(0)
    const duration = ref(0)

    // --- ÉTAT UI (Tes noms d'origine) ---
    const trackBottomPlayerOn = ref<boolean>(false)
    const trackFullPlayerOn = ref<boolean>(false)

    // --- LOGIQUE INTERNE ---
    audio.ontimeupdate = () => {
        currentTime.value = audio.currentTime
    }
    audio.onloadedmetadata = () => {
        duration.value = audio.duration
    }
    audio.onended = () => {
        isPlaying.value = false
    }

    // --- MÉTHODES ---

    const isCurrent = (track: Musique) => {
        return currentTrack.value?.id === track.id
    }

    // Garde ton nom : toggleTrackButton
    const toggleTrackButton = (newTrack: Musique) => {
        if (currentTrack.value?.id === newTrack.id) {
            // Même musique : on toggle le Play et l'UI
            isPlaying.value = !isPlaying.value
            if (isPlaying.value) audio.play() 
            else audio.pause()

            // Ta logique de bascule UI
            if (trackFullPlayerOn.value === false) {
                trackFullPlayerOn.value = true
                trackBottomPlayerOn.value = false
            } else {
                trackFullPlayerOn.value = false
                trackBottomPlayerOn.value = true
            }
        } else {
            // Nouvelle musique
            currentTrack.value = newTrack
            audio.src = `${apihost}/audio/${newTrack.audio_url}`
            audio.play()
            
            isPlaying.value = true
            trackFullPlayerOn.value = true
            trackBottomPlayerOn.value = false
        }
    }

    // Garde ton nom : togglePlayButton
    const togglePlayButton = (newTrack: Musique) => {
        if (currentTrack.value?.id === newTrack.id) {
            isPlaying.value = !isPlaying.value
            if (isPlaying.value) audio.play()
            else audio.pause()
        } else {
            toggleTrackButton(newTrack)
        }
    }

    // Nouvelle méthode pour la barre de progression (à utiliser dans ton nouveau composant)
    const seek = (time: number) => {
        audio.currentTime = time
        currentTime.value = time
    }

    // Méthode pour fermer le plein écran sans couper la musique
    const closeFullScreen = () => {
        trackFullPlayerOn.value = false
        trackBottomPlayerOn.value = true
    }

    return {
        // États (Tes noms inchangés)
        isPlaying,
        currentTrack,
        trackBottomPlayerOn,
        trackFullPlayerOn,
        // Nouveaux états audio
        currentTime,
        duration,
        // Méthodes (Tes noms inchangés)
        isCurrent,
        togglePlayButton,
        toggleTrackButton,
        // Nouvelles méthodes
        seek,
        closeFullScreen
    }
})