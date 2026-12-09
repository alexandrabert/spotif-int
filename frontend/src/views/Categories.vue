<template>
  <div class="p-8 md:p-12">
    <div class="page-heading mb-8">
      <MenuIcon class="page-heading__icon page-heading__icon--gradient" />
      <h1 class="page-title page-title--section">Les catégories&nbsp;:</h1>
    </div>

    <Skeletons v-if="loading" variant="carte" :count="8" />
    <EmptyState v-else-if="categories.length === 0" :icon="MenuIcon" title="Aucune catégorie pour le moment" />
    <div v-else class="grid grid-cols-2 lg:grid-cols-4 gap-10">
      <CategorieCard
        v-for="org in categories"
        :key="org.id"
        :title="org.nom"
        :imageUrl="org.logo"
        variant="category"
        @click="router.push(`/categorie/${org.id}`)"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Menu as MenuIcon } from 'lucide-vue-next'
import CategorieCard from '../components/CategorieCarte.vue'
import Skeletons from '../components/ui/Skeletons.vue'
import EmptyState from '../components/ui/EmptyState.vue'
import type { Organisation } from '@/types'
import { apihost } from '@/utils/api'

const router = useRouter()
const categories = ref<Organisation[]>([])
const loading = ref(true)

onMounted(async () => {
  try {
    const response = await fetch(`${apihost}/organisations/list`)
    if (!response.ok) throw new Error(`Erreur ${response.status}`)
    categories.value = await response.json()
  } catch (error) {
    console.error('Impossible de charger les catégories :', error)
  } finally {
    loading.value = false
  }
})
</script>
