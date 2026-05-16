import { createRouter, createWebHistory } from 'vue-router'
import Accueil from '../views/Accueil.vue'
import Categories from '../views/Categories.vue'
import CategoryDetail from '../views/CategorieDetail.vue'
import Ajouter from '../views/Ajouter.vue'
import Aleatoire from '../views/Aleatoire.vue'
import Profil from '../views/Profil.vue'
import Moderation from '../views/admin/Moderation.vue'
import ModificationMusique from '../views/admin/ModifMusique.vue'
import PlaylistDetail from '../views/PlaylistDetail.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    
    {
      path: '/',
      name: 'accueil',
      component: () => import('../views/Accueil.vue'),
    },
    {
      path: '/categories',
      name: 'categories',
      component: () => import('../views/Categories.vue'),
    },
    {
      path: '/categorie/:name',
      name: 'category-detail',
      component: CategoryDetail
    },
    {
      path: '/ajouter',
      name: 'ajouter',
      component: () => import('../views/Ajouter.vue'),
    },
    {
      path: '/aleatoire',
      name: 'aleatoire',
      component: () => import('../views/Aleatoire.vue'),
    },
    {
      path: '/profil',
      name: 'profil',
      component: () => import('../views/Profil.vue'),
    },
    {
      path: '/playlist/:name',
      name: 'category-detail',
      component: PlaylistDetail
    },
    {
      path: '/moderation',
      name: 'moderation',
      component: () => import('../views/admin/Moderation.vue'),
    },
    { 
      path: '/moderation/edit/:id',
      name: 'modification-musique',
      component: ModificationMusique }
  ],
})

export default router
