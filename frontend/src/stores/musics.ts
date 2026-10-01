import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

export const musicState = defineStore('musicstate', () => {
    // --- ÉTAT AUDIO ---
    const audio = new Audio()
    const isPlaying = ref<boolean>(false)
    const currentTrack = ref<Musique>()
    
    // États pour la barre de progression
    const currentTime = ref(0)
    const duration = ref(0)
    const progress = ref(0)

    // --- ÉTAT UI (Tes noms d'origine) ---
    const trackBottomPlayerOn = ref<boolean>(false)
    const trackFullPlayerOn = ref<boolean>(false)

    // --- LOGIQUE INTERNE AUDIO ---
    audio.ontimeupdate = () => {
        currentTime.value = audio.currentTime
        if (audio.duration) {
            progress.value = (audio.currentTime / audio.duration) * 100
        }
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

    const buildAudioSource = (track: Musique): string => {
        const rawPath = (track.audio_url ?? '').trim()
        if (!rawPath) {
            console.debug('[musicState] buildAudioSource: empty audio_url', { trackId: track.id, titre: track.titre })
            return ''
        }

        const normalizedPath = rawPath.replace(/^\/+/, '').replace(/^media\//, '')
        const isRemote = /^https?:\/\//i.test(rawPath)
        const finalPath = isRemote ? rawPath : `${apihost}/media/${normalizedPath}`

        console.debug('[musicState] buildAudioSource', {
            trackId: track.id,
            titre: track.titre,
            rawPath,
            normalizedPath,
            isRemote,
            finalPath,
        })

        return finalPath
    }

    const resetPlayerState = () => {
        isPlaying.value = false
        currentTime.value = 0
        duration.value = 0
        progress.value = 0
        audio.pause()
        audio.src = ''
    }

    /**
     * toggleTrackButton : Gère l'affichage ET le changement de musique
     */
    const isMobileScreen = () => typeof window !== 'undefined' && window.matchMedia('(max-width: 767px)').matches

    const toggleTrackButton = (newTrack: Musique) => {
        if (currentTrack.value?.id === newTrack.id) {
            // --- ON NE TOUCHE PAS À ISPLAYING ICI ---
            // On se contente de basculer l'affichage (Full <-> Bottom)
            if (trackFullPlayerOn.value == false) {
                trackFullPlayerOn.value = true
                trackBottomPlayerOn.value = false
            } else {
                trackFullPlayerOn.value = false
                trackBottomPlayerOn.value = true
            }
        } else {
            // Nouvelle musique : on charge et on joue
            const audioPath = buildAudioSource(newTrack)
            if (!audioPath) {
                currentTrack.value = newTrack
                resetPlayerState()
                return
            }

            currentTrack.value = newTrack
            audio.src = audioPath
            audio.play()

            isPlaying.value = true
            trackFullPlayerOn.value = isMobileScreen()
            trackBottomPlayerOn.value = !trackFullPlayerOn.value
        }
    }

    /**
     * togglePlayButton : Gère uniquement la Lecture / Pause
     */
    const togglePlayButton = (newTrack?: Musique) => {
        // Si on ne passe pas de track (cas du bouton central du lecteur complet)
        // on utilise la musique actuellement chargée
        const target = newTrack || currentTrack.value;

        if (!target) return; // Si rien n'est chargé, on ne fait rien

        if (currentTrack.value?.id === target.id) {
            // C'est la même musique : on agit uniquement sur le son
            if (isPlaying.value) {
                audio.pause();
            } else {
                audio.play();
            }
            isPlaying.value = !isPlaying.value;
        } else {
            // C'est une autre musique : on appelle la fonction de changement
            toggleTrackButton(target);
        }
    }

    const openAndPlayTrack = (track: Musique) => {
        const audioPath = buildAudioSource(track)
        if (!audioPath) {
            currentTrack.value = track
            resetPlayerState()
            return
        }

        currentTrack.value = track
        audio.src = audioPath
        audio.play()
        isPlaying.value = true
        trackFullPlayerOn.value = isMobileScreen()
        trackBottomPlayerOn.value = !trackFullPlayerOn.value
    }

    const seek = (time: number) => {
        audio.currentTime = time
        currentTime.value = time
    }

    const closeFullScreen = () => {
        trackFullPlayerOn.value = false
        trackBottomPlayerOn.value = true
    }

    return {
        // États
        isPlaying,
        currentTrack,
        trackBottomPlayerOn,
        trackFullPlayerOn,
        currentTime,
        duration,
        progress,
        // Méthodes
        isCurrent,
        togglePlayButton,
        toggleTrackButton,
        openAndPlayTrack,
        seek,
        closeFullScreen
    }
})