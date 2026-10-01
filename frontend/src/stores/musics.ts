import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'

export const musicState = defineStore('musicstate', () => {
    // --- ÉTAT AUDIO ---
    const audio = new Audio()
    const isPlaying = ref<boolean>(false)
    const currentTrack = ref<Musique>()
    const queue = ref<Musique[]>([])
    const queueIndex = ref<number>(-1)
    
    // États pour la barre de progression
    const currentTime = ref(0)
    const duration = ref(0)
    const progress = ref(0)

    // --- ÉTAT UI (Tes noms d'origine) ---
    const trackBottomPlayerOn = ref<boolean>(false)
    const trackFullPlayerOn = ref<boolean>(false)
    const hasNextTrack = computed(() => queueIndex.value >= 0 && queueIndex.value < queue.value.length - 1)
    const hasPreviousTrack = computed(() => queueIndex.value > 0)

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
        if (hasNextTrack.value) {
            playNextTrack(trackFullPlayerOn.value)
            return
        }
        isPlaying.value = false
        currentTime.value = 0
        duration.value = 0
        progress.value = 0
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

    const setQueue = (tracks: Musique[], startTrack?: Musique) => {
        const sanitized = tracks.filter((track) => Boolean(track?.id))
        queue.value = sanitized

        if (!startTrack) {
            queueIndex.value = sanitized.length ? 0 : -1
            return
        }

        const nextIndex = sanitized.findIndex((track) => track.id === startTrack.id)
        queueIndex.value = nextIndex >= 0 ? nextIndex : 0
    }

    const playNextTrack = (openFull = false) => {
        if (!hasNextTrack.value) return false

        queueIndex.value += 1
        const nextTrack = queue.value[queueIndex.value]
        if (!nextTrack) return false

        openAndPlayTrack(nextTrack, openFull || trackFullPlayerOn.value)
        return true
    }

    const playPreviousTrack = (openFull = false) => {
        if (!hasPreviousTrack.value) return false

        queueIndex.value -= 1
        const previousTrack = queue.value[queueIndex.value]
        if (!previousTrack) return false

        openAndPlayTrack(previousTrack, openFull || trackFullPlayerOn.value)
        return true
    }

    /**
     * toggleTrackButton : Gère l'affichage ET le changement de musique
     */
    const isMobileScreen = () => typeof window !== 'undefined' && window.matchMedia('(max-width: 767px)').matches

    const toggleTrackButton = (newTrack: Musique) => {
        const isSameTrack = currentTrack.value?.id === newTrack.id

        if (isSameTrack) {
            if (trackFullPlayerOn.value) {
                closeFullScreen()
                return
            }

            if (!trackFullPlayerOn.value && currentTrack.value) {
                trackFullPlayerOn.value = isMobileScreen()
                trackBottomPlayerOn.value = !trackFullPlayerOn.value
                return
            }
        }

        const queueMatch = queue.value.findIndex((track) => track.id === newTrack.id)
        if (queueMatch >= 0) {
            queueIndex.value = queueMatch
        } else if (!queue.value.length) {
            queue.value = [newTrack]
            queueIndex.value = 0
        } else {
            queue.value = [newTrack, ...queue.value]
            queueIndex.value = 0
        }

        const shouldOpenFull = !trackFullPlayerOn.value || isSameTrack === false
        openAndPlayTrack(newTrack, shouldOpenFull)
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

    const openAndPlayTrack = (track: Musique, openFull = true) => {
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

        trackFullPlayerOn.value = openFull && isMobileScreen()
        trackBottomPlayerOn.value = !trackFullPlayerOn.value
    }

    const seek = (time: number) => {
        audio.currentTime = time
        currentTime.value = time
    }

    const closeFullScreen = () => {
        trackFullPlayerOn.value = false
        trackBottomPlayerOn.value = Boolean(currentTrack.value)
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
        queue,
        queueIndex,
        hasNextTrack,
        hasPreviousTrack,
        // Méthodes
        isCurrent,
        togglePlayButton,
        toggleTrackButton,
        openAndPlayTrack,
        setQueue,
        playNextTrack,
        playPreviousTrack,
        seek,
        closeFullScreen
    }
})