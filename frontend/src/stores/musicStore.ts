//import { get } from 'https';
import type { MockTracker } from 'node:test';

import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

// --- TYPES (Basés sur ton cahier des charges) ---
export interface User {
  id?: number;
  prenom: string;
  nom: string;
  compte_minet?: string;
  admin?: boolean;
}

export interface Musique {
  id: number;
  titre: string;
  auteur: number;
  cover: string;     // Représente "pochette"
  likes: number;
  vues: number;
  audio_url: string; // Représente "fichier_mp3"
  lien_ext: string | null,
  statut: 'en_attente' | 'validee' | 'rejetee' | 'cachée';
  propose_par: number;
  
}
export interface Organisation {
  id: number;
  nom: string;
  type: 'association' | 'club' | "mandat" | "liste";
  parent_id: number | null; // L'ID de l'association parente pour les clubs
  logo: string;
  status: 'public' | 'cachée'; // Pour gérer la visibilité des musiques associées
}

export interface Playlist {
  id: number;
  name: string;
  // La cover est optionnelle car "Titres likés" n'en a pas
  cover?: string; 
}

export const useMusicStore = defineStore('music', () => {
  // --- MOCK DATA ---
  const currentUser = ref<User>({
    prenom: 'Alexandra',
    nom: 'BERT',
    compte_minet: 'alexandra.bert',
    admin: true, // Change à false pour tester le rôle utilisateur classique
  })
  const userPlaylists = ref<Playlist[]>([
    // La playlist spéciale "Titres likés"
    { id: 0, name: 'Titres likés' },
    // D'autres playlists de l'utilisateur
    { id: 1, name: 'Playlist 1', cover: 'https://placehold.co/400x400/282828/FFF?text=P1' },
    { id: 2, name: 'Playlist 2', cover: 'https://placehold.co/400x400/282828/FFF?text=P2' },
  ]);
  
  const categories = ref<string[]>(['BDE', 'INTv', 'ASINT', 'BDA', 'MiNET'])

  const organisations = ref<Organisation[]>([
    { id: 1, nom: 'BDE', type: 'association', parent_id: null, logo: '/logos/bde.png' , status: 'public'},
    { id: 2, nom: 'INTv', type: 'club', parent_id: 1, logo: '/logos/intv.png' , status: 'cachée'},
    { id: 3, nom: 'ASINT', type: 'association', parent_id: null, logo: '/logos/asint.svg' , status: 'public'},
    { id: 4, nom: 'BDA', type: 'association', parent_id: null, logo: '/logos/bda.png' , status: 'public'},
    { id: 5, nom: 'MiNET', type: 'association', parent_id: null, logo: '/logos/minet_noir.png' , status: 'public'}, // ID 5 au lieu de 3
    { id: 8, nom: 'Lycan', type: 'liste', parent_id: 1, logo: '/logos/lycan.png' , status: 'public'},
    { id: 9, nom: 'Hydra', type: 'liste', parent_id: 1, logo: '/logos/hydra.png' , status: 'public'},
    { id: 10, nom: 'BPM', type: 'club', parent_id: 1, logo: '/logos/bpm.png' , status: 'public'}, 
    { id: 11, nom: 'Kenobi', type: 'mandat', parent_id: 3, logo: '/logos/kenobi.png' , status: 'public'}, 
    // ...
  ]);

  const mockTracks = ref<Musique[]>([
    // "auteur" doit être l'ID de l'organisation correspondante
    { id: 1, titre: 'Lycan dans la nuit', auteur: 8, audio_url: '/mock/audio1.mp3', lien_ext: 'https://youtu.be/2xvD0SCpits', statut : "validee", likes: 20, vues: 1200, cover: '', propose_par: 1},
    { id: 2, titre: 'Rapportage confidentiel', auteur: 2, audio_url: '/mock/audio2.mp3', lien_ext: '', statut : "en_attente", likes: 20, vues: 450, cover: '', propose_par: 1 },
    { id: 3, titre: '26 BPMRTC', auteur: 10, audio_url: '/mock/audio3.mp3', lien_ext: '', statut : "validee", likes: 20, vues: 300, cover: '', propose_par: 1 },
    { id: 4, titre: 'Rock your Boris', auteur: 4, audio_url: '/mock/audio4.mp3', lien_ext: '', statut : "validee", likes: 20, vues: 150, cover: '', propose_par: 1 },
    { id: 5, titre: 'Traque', auteur: 9, audio_url: '/mock/audio4.mp3', lien_ext: '', statut : "validee", likes: 20, vues: 150, cover: '', propose_par: 1 },
    { id: 6, titre: 'Asint toute la night', auteur: 11, audio_url: '/mock/audio4.mp3', lien_ext: '', statut : "validee", likes: 20, vues: 150, cover: '', propose_par: 1 }
  ]);

  // --- ACTIONS ADMIN ---

  function updateTrackData(trackId: number, updatedData: Partial<Musique>) {
    const index = mockTracks.value.findIndex(t => t.id === trackId);
    if (index !== -1) {
      mockTracks.value[index] = { ...mockTracks.value[index], ...updatedData };
      console.log(`✅ Titre ${trackId} mis à jour par l'admin`);
    }
  }
  



  const vedettes = ref<number[]>([1, 3]); // IDs des musiques en vedette

  const allVedettes = computed(() => {
    // On filtre les musiques dont l'ID est dans la liste "vedettes"
    return mockTracks.value.filter(t => vedettes.value.includes(t.id))
  })

  // On s'assure que le retour est bien typé Musique | null
  const firstVedette = computed((): MockTracker | null => {
      if (vedettes.value.length === 0) return null;
      return mockTracks.value.find(t => t.id === vedettes.value[0]) || null;
  })

function toggleVedette(trackId: number): boolean {
    const index = vedettes.value.indexOf(trackId);
    
    if (index > -1) {
        // Déjà en vedette, on l'enlève
        vedettes.value.splice(index, 1);
        return true;
    } else {
        // Pas en vedette, on vérifie la limite
        if (vedettes.value.length >= 2) {
            alert("Erreur : Il ne peut y avoir que 2 titres maximum en vedette.");
            return false;
        }
        vedettes.value.push(trackId);
        return true;
    }
}
  // --- STATE DU LECTEUR ---
  const currentTrack = ref<Musique | null>(null)
  const isPlaying = ref<boolean>(false)

  const isFullScreen = ref<boolean>(false)
  const getOrganisationById = (id: string | number) => {
    return organisations.value.find(o => o.id === Number(id))
  }

  // 2. Définition de la fonction qui renvoie le NOM
  const getNomByOrgId = (id: number): string => {
    const org = getOrganisationById(id)
    return org ? org.nom : 'Inconnu'
  }
  function toggleFullScreen() {
    if (currentTrack.value) {
      isFullScreen.value = !isFullScreen.value
    }
  }

  // --- ACTIONS ---
  function playTrack(track: Musique) {
    if (currentTrack.value?.id === track.id) {
      isPlaying.value = !isPlaying.value; // Toggle Play/Pause
    } else {
      currentTrack.value = track;
      isPlaying.value = true;
    }
  }

  function toggleTrackPlay(track: Musique) {
    if (currentTrack.value?.id === track.id) {
      // Si c'est la même musique, on bascule Play/Pause
      isPlaying.value = !isPlaying.value;
    } else {
      // Si c'est une nouvelle musique, on la charge et on lance (sans plein écran)
      currentTrack.value = track;
      isPlaying.value = true;
    }
  }

  function toggleOrganisationVisibility(orgId: number) {
    const org = organisations.value.find(o => o.id === orgId);
    if (org) {
      if (org.status === 'cachée') {
        org.status = 'public';
      } else {
        org.status = 'cachée';
      }
    }
  }

  function getLienExt(track: Musique) {
    return track.lien_ext;
  }
  function openAndPlayTrack(track: Musique) {
    currentTrack.value = track; // On charge la musique
    isPlaying.value = true;     // On force la lecture
    isFullScreen.value = true;  // On ouvre le lecteur plein écran !
  }

  // Liste des IDs des musiques likées par l'utilisateur
  const likedTrackIds = ref<number[]>([]);

  // Action pour liker / déliker
  function toggleLike(trackId: number) {
    const index = likedTrackIds.value.indexOf(trackId);
    
    // On trouve la musique dans les mocks pour mettre à jour le compteur visuel
    const track = mockTracks.value.find(t => t.id === trackId);

    if (index > -1) {
      // Déjà liké -> on retire
      likedTrackIds.value.splice(index, 1);
      if (track) track.likes--;
    } else {
      // Pas encore liké -> on ajoute
      likedTrackIds.value.push(trackId);
      if (track) track.likes++;
    }
  }

  // Helper pour savoir si un son est liké
  const isLiked = (trackId: number) => likedTrackIds.value.includes(trackId);

  // Petit Helper pour trouver le logo d'une musique
  const getOrganisationLogo = (orgId: number) => {
    const org = organisations.value.find(o => o.id === orgId);
    return org ? org.logo : '/logos/default.svg';
  };

  const getLogoById = (id: number) => {
  // On cherche l'organisation qui possède l'ID demandé
  const org = organisations.value.find(o => o.id === id);
    if (org) {
      return org.logo; // Retourne /logos/intv.png, /logos/bde.png, etc.
    }
    return '/logos/default.png'; // Fallback ultime
  };

  // Helper 2 : Trouver un logo par le NOM (pour les catégories/filtres)
  const getLogoByName = (name: string) => {
    const searchName = name.trim().toLowerCase();
  
    const org = organisations.value.find(
      o => o.nom.trim().toLowerCase() === searchName
    );
    if (org) {
    console.log(`✅ Logo trouvé pour ${name} : ${org.logo}`);
    return org.logo;
  }
  
  console.error(`❌ AUCUNE organisation trouvée pour le nom : "${name}"`);
  return '/logos/inconnu.png'; 
  };

  return {
    currentUser, 
    categories, 
    mockTracks, 
    vedettes,
    allVedettes,
    firstVedette,
    userPlaylists,
    organisations,
    currentTrack,
    isPlaying,
    playTrack, 
    isFullScreen,
    toggleFullScreen, 
    toggleTrackPlay,
    openAndPlayTrack,
    toggleLike,
    isLiked,
    getLienExt,
    likedTrackIds,
    getOrganisationLogo,
    getLogoById,
    getLogoByName,
    updateTrackData,
    toggleVedette,
    getNomByOrgId,
    getOrganisationById,
    toggleOrganisationVisibility,
    
  }
})  
