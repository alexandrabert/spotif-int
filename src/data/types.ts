export type MusicItem = {
  titre: string;
  auteur: string;
  lien: string;
};

export type CategoryInfo = {
  id: string;
  color: string;
  link: string | null;
  displayName: string;
  musics: MusicItem[];
};

export type CategoriesData = Record<string, CategoryInfo>;

export type MusicData = Record<string, MusicItem[]>;
