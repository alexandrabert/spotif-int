import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { Musique } from '@/types'
import { apihost } from '@/utils/api'
import { beginListen, cancelListen, finishListen } from '@/utils/listens'

export const musicState = defineStore('musicstate', () => {
    // --- ÉTAT AUDIO ---
    const audio = new Audio()
    const isPlaying = ref<boolean>(false)
    const currentTrack = ref<Musique>()
    const queue = ref<Musique[]>([])
    const queueIndex = ref<number>(-1)
    // D'où vient la file en cours (« Aléatoire », « Titres likés », nom d'une asso...) :
    // chaque liste a sa propre file, ouvrir une autre page ne la remplace pas.
    const queueSource = ref<string | null>(null)
    // Liste d'origine de la file (sans les « Lire après ») : sert à savoir si on relance la même liste
    let queueListIds: number[] = []
    // Répétition : désactivée, toute la file en boucle, ou le son en cours
    const repeatMode = ref<'off' | 'all' | 'one'>('off')
    // Son illisible (fichier absent, format refusé...) : message court affiché par les lecteurs
    const playbackError = ref('')
    
    // États pour la barre de progression
    const currentTime = ref(0)
    const duration = ref(0)
    const progress = ref(0)

    // --- ÉTAT UI (Tes noms d'origine) ---
    const trackBottomPlayerOn = ref<boolean>(false)
    const trackFullPlayerOn = ref<boolean>(false)
    const hasNextTrack = computed(
        () =>
            queueIndex.value >= 0 &&
            (queueIndex.value < queue.value.length - 1 || (repeatMode.value === 'all' && queue.value.length > 1)),
    )
    const hasPreviousTrack = computed(() => queueIndex.value > 0)

    // --- LOGIQUE INTERNE AUDIO ---
    const syncTime = () => {
        currentTime.value = audio.currentTime
        if (audio.duration) {
            progress.value = (audio.currentTime / audio.duration) * 100
        }
    }
    // timeupdate n'arrive que ~4 fois par seconde (barre saccadée) : pendant la lecture,
    // on suit plutôt l'audio à chaque image affichée.
    let frame = 0
    const followPlayback = () => {
        syncTime()
        frame = requestAnimationFrame(followPlayback)
    }
    audio.ontimeupdate = () => {
        if (!frame) syncTime()
    }
    // Vue : le ticket d'écoute est demandé quand le son démarre vraiment (pas au simple chargement)
    let listenPending = false
    const setVues = (trackId: number, vues: number) => {
        for (const track of [currentTrack.value, ...queue.value]) {
            if (track?.id === trackId) track.vues = vues
        }
    }
    audio.onplaying = () => {
        isPlaying.value = true
        failuresInARow = 0
        if (listenPending && currentTrack.value) {
            listenPending = false
            beginListen(currentTrack.value)
        }
        cancelAnimationFrame(frame)
        frame = requestAnimationFrame(followPlayback)
    }
    audio.onpause = () => {
        cancelAnimationFrame(frame)
        frame = 0
        syncTime()
    }
    // Lecture refusée par le navigateur (pas encore d'interaction) ou fichier illisible
    const safePlay = () => {
        audio.play().catch(() => {
            isPlaying.value = false
        })
    }

    // Fichier illisible : avant, la file restait bloquée sur ce son (pas d'« ended »).
    // Maintenant on le signale et on passe au suivant.
    let skipTimer: ReturnType<typeof setTimeout> | undefined
    let failuresInARow = 0 // évite de tourner en rond si toute la file est illisible
    const skipUnplayable = (message: string) => {
        playbackError.value = message
        isPlaying.value = false
        clearTimeout(skipTimer)
        failuresInARow += 1
        if (failuresInARow > queue.value.length) return
        skipTimer = setTimeout(() => {
            if (hasNextTrack.value) playNextTrack()
        }, 1500)
    }
    audio.onerror = () => {
        if (!audio.getAttribute('src')) return // src vidé volontairement
        skipUnplayable('Cette musique est illisible, passage à la suivante.')
    }
    audio.onloadedmetadata = () => {
        // Durée mesurée une fois par le serveur ; celle du fichier seulement si elle manque encore
        duration.value = currentTrack.value?.duree || audio.duration
    }
    audio.onended = () => {
        const finished = currentTrack.value
        if (finished) {
            finishListen(finished).then((vues) => {
                if (vues !== null) setVues(finished.id, vues)
            })
        }
        if (repeatMode.value === 'one') {
            listenPending = true // chaque écoute en boucle est une nouvelle écoute
            audio.currentTime = 0
            safePlay()
            return
        }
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
        if (!rawPath) return '' // lien pas encore converti en MP3
        if (/^https?:\/\//i.test(rawPath)) return rawPath
        const normalizedPath = rawPath.replace(/^\/+/, '').replace(/^media\//, '')
        return `${apihost}/media/${normalizedPath}`
    }

    const resetPlayerState = () => {
        isPlaying.value = false
        currentTime.value = 0
        duration.value = 0
        progress.value = 0
        audio.pause()
        audio.src = ''
    }

    const setQueue = (tracks: Musique[], startTrack?: Musique, source: string | null = null) => {
        const sanitized = tracks.filter((track) => Boolean(track?.id))
        queue.value = sanitized
        queueSource.value = source
        queueListIds = sanitized.map((track) => track.id)

        if (!startTrack) {
            queueIndex.value = sanitized.length ? 0 : -1
            return
        }

        const nextIndex = sanitized.findIndex((track) => track.id === startTrack.id)
        queueIndex.value = nextIndex >= 0 ? nextIndex : 0
    }

    const playNextTrack = (openFull = false) => {
        if (!hasNextTrack.value) return false

        queueIndex.value = (queueIndex.value + 1) % queue.value.length // boucle si « répéter tout »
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

    /**
     * Le son en cours est relancé depuis une autre liste (ex. il jouait depuis Aléatoire et
     * on appuie dessus dans une playlist) : la file devient cette liste, sans couper le son.
     * Avant, la file restait l'ancienne et « suivant » partait ailleurs.
     */
    const adoptList = (track: Musique, list?: Musique[], source: string | null = null) => {
        if (!list || currentTrack.value?.id !== track.id) return
        const sameList =
            queueSource.value === source &&
            queueListIds.length === list.length &&
            queueListIds.every((id, i) => id === list[i]?.id)
        if (!sameList) setQueue(list, track, source)
    }

    const toggleTrackButton = (newTrack: Musique, list?: Musique[], source: string | null = null) => {
        const isSameTrack = currentTrack.value?.id === newTrack.id
        adoptList(newTrack, list, source)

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

        if (list) {
            // Lancé depuis une liste : la file devient cette liste, et seulement elle
            setQueue(list, newTrack, source)
        } else {
            const queueMatch = queue.value.findIndex((track) => track.id === newTrack.id)
            if (queueMatch >= 0) {
                queueIndex.value = queueMatch
            } else {
                setQueue([newTrack], newTrack, null) // son isolé : il ne se mélange pas à la file en cours
            }
        }

        const shouldOpenFull = !trackFullPlayerOn.value || isSameTrack === false
        openAndPlayTrack(newTrack, shouldOpenFull)
    }

    /**
     * togglePlayButton : Gère uniquement la Lecture / Pause
     */
    const togglePlayButton = (newTrack?: Musique, list?: Musique[], source: string | null = null) => {
        // Si on ne passe pas de track (cas du bouton central du lecteur complet)
        // on utilise la musique actuellement chargée
        const target = newTrack || currentTrack.value;

        if (!target) return; // Si rien n'est chargé, on ne fait rien

        if (currentTrack.value?.id === target.id) {
            adoptList(target, list, source)
            // C'est la même musique : on agit uniquement sur le son
            if (isPlaying.value) {
                audio.pause();
            } else {
                safePlay();
            }
            isPlaying.value = !isPlaying.value;
        } else {
            // C'est une autre musique : on appelle la fonction de changement
            toggleTrackButton(target, list, source);
        }
    }

    const openAndPlayTrack = (track: Musique, openFull = true) => {
        clearTimeout(skipTimer)
        playbackError.value = ''
        cancelListen() // la musique précédente n'est pas allée au bout
        listenPending = false
        const audioPath = buildAudioSource(track)
        if (!audioPath) {
            currentTrack.value = track
            resetPlayerState()
            // Lien YouTube / SoundCloud pas encore converti en MP3
            skipUnplayable("Cette musique n'est pas encore disponible, passage à la suivante.")
            trackFullPlayerOn.value = openFull && isMobileScreen()
            trackBottomPlayerOn.value = !trackFullPlayerOn.value
            return
        }

        currentTrack.value = track
        duration.value = track.duree ?? 0
        listenPending = true
        audio.src = audioPath
        safePlay()
        isPlaying.value = true

        trackFullPlayerOn.value = openFull && isMobileScreen()
        trackBottomPlayerOn.value = !trackFullPlayerOn.value
    }

    /**
     * Remplace la suite de la file sans couper le son en cours
     * (ex. « Mélanger » dans Aléatoire pendant qu'un son aléatoire joue).
     */
    const refreshQueue = (tracks: Musique[], source: string) => {
        const current = currentTrack.value
        if (queueSource.value !== source || !current) return
        queue.value = [current, ...tracks.filter((track) => track.id !== current.id)]
        queueIndex.value = 0
        queueListIds = queue.value.map((track) => track.id)
    }

    /**
     * « Lire après » : la musique passe juste après celle en cours, sans couper le son.
     * Si rien n'est chargé, elle est lancée tout de suite.
     */
    const playAfter = (track: Musique) => {
        const current = currentTrack.value
        if (!current) {
            toggleTrackButton(track)
            return
        }
        if (current.id === track.id) return
        // Déjà plus loin dans la file : on la déplace plutôt que de la doubler
        const rest = queue.value.filter((t, i) => i <= queueIndex.value || t.id !== track.id)
        rest.splice(queueIndex.value + 1, 0, track)
        queue.value = rest
    }

    const cycleRepeat = () => {
        repeatMode.value = repeatMode.value === 'off' ? 'all' : repeatMode.value === 'all' ? 'one' : 'off'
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
        queueSource,
        repeatMode,
        playbackError,
        hasNextTrack,
        hasPreviousTrack,
        // Méthodes
        isCurrent,
        togglePlayButton,
        toggleTrackButton,
        openAndPlayTrack,
        setQueue,
        refreshQueue,
        playAfter,
        cycleRepeat,
        playNextTrack,
        playPreviousTrack,
        seek,
        closeFullScreen
    }
})