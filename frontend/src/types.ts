// --- ENUMS --- //

export enum TypeOrganisation {
  ASSOCIATION = "association",
  CLUB = "club",
  MANDAT = "mandat",
  LISTE = "liste",
  CREW = "crew"
}

export enum StatutMusique {
  EN_ATTENTE = "en_attente",
  VALIDEE = "validee",
  REFUSEE = "refusee",
  MASQUEE = "masquee"
}

export enum StatutOrganisation {
  PUBLIC = "public",
  PRIVE = "masquee"
}

// --- MODELES DE DONNEES --- //

export interface Organisation {
  id: number;
  nom: string;
  type: TypeOrganisation;
  lien: string | null;
  logo: string | null;
  status: StatutOrganisation;
  parent_id: number | null;
  date_creation: string; // Date au format ISO (ex: "2023-10-26T10:00:00")
  date_suppression: string | null;
  color: string | null;

  // Relations (Optionnelles selon ce que l'API décide de renvoyer)
  parent?: Organisation | null;
  enfants?: Organisation[];
  musiques?: Musique[];
}

export interface User {
  id: number;
  username_minet: string;
  prenom: string | null;
  nom: string | null;
  admin: boolean;

  // Relations
  musiques_proposees?: Musique[];
  playlists?: Playlist[];
  liked_musiques?: LikedMusique[];
  listen_history?: ListenHistory[];
}

export interface Musique {
  id: number;
  titre: string;
  organisation_id: number;
  audio_url: string;
  lien_ext: string | null;
  cover: string | null;
  status: StatutMusique;
  uploader_id: number;
  liked: number;
  vues: number;
  duree?: number | null; // secondes, mesurée une fois par le serveur
  date_creation: string;
  date_suppression: string | null;

  // Relations
  organisation?: Organisation | null;
  uploadeur?: User | null;
  playlist_links?: PlaylistMusique[];
  liked_links?: LikedMusique[];
  history_links?: ListenHistory[];
  vedette_link?: Vedette | null;
}

export interface Vedette {
  id: number;
  musique_id: number;
  
  // Relations
  musique?: Musique | null;
}

// --- TABLES DE LIAISON (Relations Many-to-Many) --- //

export interface PlaylistMusique {
  playlist_id: number;
  musique_id: number;
  
  // Relations
  playlist?: Playlist | null;
  musique?: Musique | null;
}

export interface Playlist {
  id: number;
  nom: string;
  user_id: number;
  
  // Relations
  user?: User | null;
  musique_links?: PlaylistMusique[];
}

export interface LikedMusique {
  user_id: number;
  musique_id: number;
  
  // Relations
  user?: User | null;
  musique?: Musique | null;
}

export interface ListenHistory {
  id: number;
  user_id: number;
  musique_id: number;
  timestamp: string; // Date au format ISO
  
  // Relations
  user?: User | null;
  musique?: Musique | null;
}