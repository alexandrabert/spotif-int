import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Accueil from '../views/Accueil.vue'
import Categories from '../views/Categories.vue'
import CategoryDetail from '../views/CategorieDetail.vue'
import Ajouter from '../views/Ajouter.vue'
import Aleatoire from '../views/Aleatoire.vue'
import Profil from '../views/Profil.vue'
import PlaylistDetail from '../views/PlaylistDetail.vue'
import Moderation from '../views/admin/Moderation.vue'
import ModificationMusique from '../views/admin/ModifMusique.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login',
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/accueil',
      name: 'accueil',
      component: Accueil,
    },
    {
      path: '/categories',
      name: 'categories',
      component: Categories,
    },
    {
      path: '/categorie/:id',
      name: 'category-detail',
      component: CategoryDetail,
    },
    {
      path: '/ajouter',
      name: 'ajouter',
      component: Ajouter,
    },
    {
      path: '/aleatoire',
      name: 'aleatoire',
      component: Aleatoire,
    },
    {
      path: '/profil',
      name: 'profil',
      component: Profil,
    },
    {
      path: '/playlist/:name',
      name: 'playlist-detail',
      component: PlaylistDetail,
    },
    {
      path: '/moderation',
      name: 'moderation',
      component: Moderation,
    },
    {
      path: '/moderation/edit/:id',
      name: 'modification-musique',
      component: ModificationMusique,
    },
  ],
})

export default router
