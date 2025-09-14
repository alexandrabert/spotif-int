// Types pour les différents composants multimédia

export interface MediaInfo {
  type: "youtube" | "soundcloud" | "local" | null;
  url: string;
  videoId?: string; // Pour YouTube
}

export interface MusicItemProps {
  titre: string;
  auteur: string;
  lien: string;
  category: string;
}

export interface MediaPlayerProps {
  mediaInfo: MediaInfo;
  isVisible: boolean;
}

export interface ToggleButtonProps {
  mediaInfo: MediaInfo;
  onToggle: () => void;
  isVisible: boolean;
}

export interface AuthorImageProps {
  auteur: string;
  category: string;
}

export interface YouTubePlayerProps {
  videoId: string;
  title?: string;
}

export interface SoundCloudPlayerProps {
  url: string;
  title?: string;
}

export interface LocalMediaPlayerProps {
  url: string;
  title?: string;
  type: "video" | "audio";
}
