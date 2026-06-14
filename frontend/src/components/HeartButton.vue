<template>
    <div class="flex items-center gap-1">
        <span class="text-xs font-medium">{{ track.liked || 0 }}</span>
        <button @click.stop="storelike.toggleLike(track)">
            <HeartIcon 
            class="w-5 h-5 transition-colors" 
            :class="storelike.isLiked(track.id) ? 'fill-current' : ''" 
            />
        </button>
    </div>
</template>

<script setup lang="ts">

import { musicState } from '../stores/musics' 
import { musicLikeStore } from '../stores/likes' 
import { HeartIcon } from 'lucide-vue-next'
import type { Musique, Organisation } from '@/types'
import {apihost} from '@/utils/api'

const props = defineProps<{
  track: Musique // On utilise le modèle de la base de données
}>()

const storemusic = musicState()
const storelike = musicLikeStore()
</script>

