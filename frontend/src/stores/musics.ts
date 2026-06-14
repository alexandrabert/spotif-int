import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Musique, Organisation } from '@/types'

export const musicState = defineStore('musicstate', () => {
    const isPlaying = ref<boolean>(false);
    const currentTrack = ref<Musique>();
    const isCurrent = (track: Musique) => {
        if (currentTrack.value?.id === track.id) {
            return true;
        } else {
            return false;
        }
    };

    const trackBottomPlayerOn = ref<boolean>(false); // Le petit player
    const trackFullPlayerOn = ref<boolean>(false); // Le player plein ecran
    const toggleTrackButton = (newTrack: Musique) => {
        // Si c'est la même musique
        if (currentTrack.value?.id === newTrack.id) {
            isPlaying.value = !isPlaying.value;
            if (trackFullPlayerOn.value == false) {
                trackFullPlayerOn.value = true;
                trackBottomPlayerOn.value = false;

            } else if (trackFullPlayerOn.value == true) {
                trackFullPlayerOn.value = false;
                trackBottomPlayerOn.value = true;
            }
        }
        else {
            currentTrack.value = newTrack;
            isPlaying.value = true;
            trackFullPlayerOn.value = true;
            trackBottomPlayerOn.value = false;
        };
    };
    const togglePlayButton = (newTrack: Musique) => {
        if (currentTrack.value?.id === newTrack.id) {
            isPlaying.value = !isPlaying.value 
        } else {
            toggleTrackButton(newTrack)
        }
    }
    
    
    return {
        isPlaying,
        currentTrack,
        isCurrent,
        trackBottomPlayerOn,
        trackFullPlayerOn,
        togglePlayButton,
        toggleTrackButton,
    }
})