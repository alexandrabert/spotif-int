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
import ModificationOrganisation from '../views/admin/ModifOrganisation.vue'
import CatalogueModeration from '../views/admin/CatalogueModeration.vue'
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
    },
    {
      path: '/playlist/:id',
      meta: { requiresAuth: true },
      name: 'playlist-detail',
      component: PlaylistDetail,
    },
    // Modération en plein écran ; `depth` : une page plus profonde glisse par-dessus depuis la droite (App.vue).
    // modération (1) › catalogue, asso / club (2) › modification d'une musique (3)
    {
      path: '/moderation',
      meta: { requiresAdmin: true, depth: 1 },
      name: 'moderation',
      component: Moderation,
    },
    {
      path: '/profil/moderation', // ancienne adresse
      redirect: '/moderation',
    },
    {
      path: '/moderation/catalogue',
      meta: { requiresAdmin: true, depth: 2 },
      name: 'catalogue-moderation',
      component: CatalogueModeration,
    },
    {
      path: '/moderation/edit/:id',
      meta: { requiresAdmin: true, depth: 3 }, // ouverte depuis la modération ou le catalogue
      name: 'modification-musique',
      component: ModificationMusique,
    },
    {
      // Page d'une asso / d'un club : ses listes, mandats et crews
      path: '/moderation/organisation/:id',
      meta: { requiresAdmin: true, depth: 2 },
      name: 'modification-organisation',
      component: ModificationOrganisation,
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
