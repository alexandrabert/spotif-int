import { createRouter, createWebHistory } from 'vue-router'
import Accueil from '../views/Accueil.vue'
import Categories from '../views/Categories.vue'
import CategoryDetail from '../views/CategorieDetail.vue'
import ModificationMusique from '../views/admin/ModifMusique.vue'
import PlaylistDetail from '../views/PlaylistDetail.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    
    {
      path: '/',
      name: 'login',
      component: () => import('../views/Login.vue'),
    },
    {
      path: '/accueil',
      name: 'accueil',
      component: () => import('../views/Accueil.vue'),
    },
    {
      path: '/categories',
      name: 'categories',
      component: () => import('../views/Categories.vue'),
    },
    {
      path: '/categorie/:id',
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
      name: 'playlist-detail',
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
