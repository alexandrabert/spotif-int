<template>
    <div class="flex items-center gap-1">
        <span class="text-xs font-medium">{{ storelike.likeCount(track) }}</span>
        <button
            @click.stop="storelike.toggleLike(track)"
            :aria-pressed="storelike.isLiked(track.id)"
            :aria-label="storelike.isLiked(track.id) ? 'Retirer des titres likés' : 'Ajouter aux titres likés'"
        >
            <HeartIcon
            class="w-5 h-5 transition-colors"
            :class="storelike.isLiked(track.id) ? 'fill-current' : ''"
            />
        </button>
    </div>
</template>

<script setup lang="ts">
import { musicLikeStore } from '../stores/likes'
import { HeartIcon } from 'lucide-vue-next'
import type { Musique } from '@/types'

defineProps<{
  track: Musique
}>()

const storelike = musicLikeStore()
</script>

