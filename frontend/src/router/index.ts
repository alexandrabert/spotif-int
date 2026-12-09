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
import { useAuthStore } from '../stores/user'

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
      meta: { requiresAuth: true },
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
      meta: { requiresAuth: true },
      name: 'profil',
      component: Profil,
      children: [
        {
          // La modération est un calque qui remonte par-dessus le profil
          path: 'moderation',
          meta: { requiresAdmin: true },
          name: 'moderation',
          component: Moderation,
        },
      ],
    },
    {
      path: '/playlist/:id',
      meta: { requiresAuth: true },
      name: 'playlist-detail',
      component: PlaylistDetail,
    },
    {
      path: '/moderation',
      redirect: '/profil/moderation',
    },
    {
      path: '/moderation/edit/:id',
      meta: { requiresAdmin: true },
      name: 'modification-musique',
      component: ModificationMusique,
    },
  ],
})

// --- GARDES DE ROUTES ---
router.beforeEach((to) => {
  const auth = useAuthStore()

  if ((to.meta.requiresAuth || to.meta.requiresAdmin) && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: 'accueil' }
  }
  // Déjà connecté : pas besoin de repasser par la page de login
  if (to.name === 'login' && auth.isAuthenticated) {
    return { name: 'accueil' }
  }
})

export default router
