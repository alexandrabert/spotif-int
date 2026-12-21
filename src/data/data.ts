import type { CategoriesData, MusicItem } from "./types";

const SECRET_PASSWORD = "SpotifINT2025!";

// Featured music for home page: reference by category and index
const featuredMusic = {
  category: "bde",
  index: 0,
};

const featuredMusic2 = {
  category: "absinthe",
  index: 0,
};

// Musiques BDE et Listes (beaucoup de contenu, donc séparé)
const musiquesBDE: MusicItem[] = [
  {
    titre: "Nos Vieux Adorés",
    auteur: "Volpe",
    lien: "https://youtu.be/1ktm9ehfdCw",
  },
  {
    titre: "Carna'WEI - WEI Irkall 2026",
    auteur: "Irkall",
    lien: "https://youtu.be/9636XZtr9yU",
  },
  {
    titre: "The Last Odyssey",
    auteur: "Irkall",
    lien: "https://youtu.be/dhcB05tHums?si=lvZihmwOvEzq8r3O&t=32",
  },
  {
    titre: "Soirée des votes",
    auteur: "Lycan",
    lien: "https://youtu.be/c5A2FW5bZdY",
  },
  {
    titre: "Respo DD",
    auteur: "Hypnøs",
    lien: "https://youtu.be/OT4cM-JGJm8",
  },
  {
    titre: "Rap du Pôle Neuilles",
    auteur: "Irkall",
    lien: "https://youtu.be/olQwDWfxMO4?si=Acgb4bMF4QduojV_",
  },
  {
    titre: "Assos",
    auteur: "Hypnøs",
    lien: "https://youtu.be/YTWFJTVTqio?list=RDYTWFJTVTqio",
  },
  {
    titre: "Hypnøs State of Mind",
    auteur: "Hypnøs",
    lien: "https://m.youtube.com/watch?v=12-CVsWCsgA",
  },
  {
    titre: "Dans ma liste ",
    auteur: "Irkall",
    lien: "https://youtu.be/uMCHsw94eOU?si=ty7oI8y7rREKgs9R",
  },
  {
    titre: "Nos Vieux Préférés",
    auteur: "Irkall",
    lien: "https://www.youtube.com/watch?v=7xyzfWX4Ibs",
  },
  {
    titre: "Le prémix d'Anastasia",
    auteur: "Hypnøs",
    lien: "https://www.youtube.com/watch?v=51wZZw84jcg",
  },
  {
    titre: "Alerte à l'INT",
    auteur: "Lycan",
    lien: "https://www.youtube.com/watch?v=MYqZ9LwJu7g",
  },
  {
    titre: "Once in a Blue Moon",
    auteur: "Lycan",
    lien: "https://youtu.be/tR7vw_kdywg",
  },
  {
    titre: "Dans la nuit (Rap des listes)",
    auteur: "Lycan",
    lien: "https://youtu.be/2xvD0SCpits",
  },
  {
    titre: "J'me coucherai pas (Rap des vieux)",
    auteur: "Lycan",
    lien: "https://youtu.be/V19GSZBOXYs",
  },
  {
    titre: "Jusqu'à gagner",
    auteur: "Lycan",
    lien: "https://youtu.be/iJ9n4g9JKXk",
  },
  {
    titre: "Traque (Rap de liste) - REMIX Fixette, Ziak",
    auteur: "HYDRA",
    lien: "https://www.youtube.com/embed/xTRPHDEBdjM",
  },
  {
    titre:
      "J'aime les vieux (Clip des vieux) - REMIX j'aime les moches, Max Doublil",
    auteur: "HYDRA",
    lien: "https://youtu.be/T_G_XxM-DE4",
  },
  {
    titre: "Souvenirs pour la vie (Rap d'offrande) - REMIX Motel de Ash",
    auteur: "HYDRA",
    lien: "https://youtu.be/L1f1CiV61vM",
  },
  {
    titre: "J'étais BDE - Rap de fin de mandat",
    auteur: "Aquila",
    lien: "https://youtu.be/mWHlm_jx06c",
  },
  {
    titre: "Il est où ce WEI ?",
    auteur: "Aquila",
    lien: "https://youtu.be/__jAxH68fsU?list=RD__jAxH68fsU",
  },
  {
    titre: "Dictature",
    auteur: "Aquila",
    lien: "https://youtu.be/nlHCbTsL4Eg",
  },
  {
    titre: "Jusqu'au dernier",
    auteur: "Aquila",
    lien: "https://youtu.be/dWEDdHaoFWI",
  },
  {
    titre: "Procus (Rap de liste)",
    auteur: "Aquila",
    lien: "https://youtu.be/yh5IVhNgzqY",
  },
  {
    titre: "Rap des vieux",
    auteur: "Aquila",
    lien: "https://youtu.be/eGuNinkpxnE",
  },
  {
    titre: "Diamant",
    auteur: "Skyfall",
    lien: "https://youtu.be/wAR7FSb7TMw?list=RDwAR7FSb7TMw",
  },
  {
    titre: "Braquage en finesse",
    auteur: "Skyfall",
    lien: "https://youtu.be/cGsilYjfYE4",
  },
  {
    titre: "Lulu & Melo",
    auteur: "Skyfall",
    lien: "https://youtu.be/h4WXL99gO2g",
  },
  {
    titre: "l'Histoire de ma liste (Julia REMIX DOJA)",
    auteur: "Astro",
    lien: "https://youtu.be/fyYrAMOy6Lc",
  },
  {
    titre: "Astro décolle",
    auteur: "Astro",
    lien: "https://youtu.be/-PwVk_ETVBg",
  },
  {
    titre: "Rap des vieux",
    auteur: "Astro",
    lien: "https://youtu.be/DSiRcOlTbaE",
  },
  {
    titre: "Rap des vieux : Sous les étoiles et les prémix",
    auteur: "Astro",
    lien: "https://youtu.be/RFG4-p0dAvk",
  },
  {
    titre: "Elle est bonne ta bière",
    auteur: "Astro",
    lien: "https://youtu.be/aZx4Gk9DgM4",
  },
  {
    titre: "Amis ou pas",
    auteur: "Astro",
    lien: "https://youtu.be/DujKxlYvuik",
  },
  {
    titre: "Retourner l'INT",
    auteur: "Asgard",
    lien: "https://youtu.be/gbHuFl6WfZg",
  },
  {
    titre: "Dans l'Edda",
    auteur: "Asgard",
    lien: "https://youtu.be/hkLFMoXLc50",
  },
  {
    titre: "R",
    auteur: "Asgard",
    lien: "https://youtu.be/qNI9rHQeyjA",
  },
  {
    titre: "Je défendrai toujours Asgard",
    auteur: "Asgard",
    lien: "https://youtu.be/gbHuFl6WfZg?t=6",
  },
  {
    titre: "Atl'ice",
    auteur: "Atlas",
    lien: "https://youtu.be/DLfdXVzLvjs?list=PLm0mNrqmLNpmTxf0_jDo2EJHzpf5xjmf5",
  },
  {
    titre: "Étoiles",
    auteur: "Horus",
    lien: "https://youtu.be/4IULsmef4io",
  },
  {
    titre: "Welcom to the party",
    auteur: "Horus",
    lien: "https://youtu.be/2m-74FB2Jc0",
  },
  {
    titre: "J'aime la bite",
    auteur: "Horus",
    lien: "https://youtu.be/FrkyVm9G7jE?list=RDFrkyVm9G7jE",
  },
  {
    titre: "The Last Stand",
    auteur: "Blaze",
    lien: "https://youtu.be/7H4mE1GL6Ko",
  },
  {
    titre: "Vérité - Rap de campagne",
    auteur: "Whispers",
    lien: "https://www.youtube.com/watch?v=AYoq9BuUW7Q",
  },
];

// Musiques INTv 

const musiquesINTv: MusicItem[] = [
  {
    titre: "L'année dernière",
    auteur: "Crewba Libre",
    lien: "https://www.youtube.com/watch?v=DRBBFt_VeNs",
  },
  {
    titre: "Assis devant",
    auteur: "Crewba Libre",
    lien: "https://www.youtube.com/watch?v=6z75V4Ozl5w",
  },
  {
    titre: "Retour de Flamme",
    auteur: "Crewba Libre",
    lien: "https://youtu.be/oP6-8HB8A_A",
  },
  {
    titre: "Démons",
    auteur: "Crewba Libre",
    lien: "https://youtu.be/9OsYU1fucj0",
  },
  {
    titre: "Agent noir Pt.3 - One by one",
    auteur: "Crewba Libre",
    lien: "https://youtu.be/w-pfFxGdm6w",
  },
  {
    titre: "Rapportage confidentiel",
    auteur: "Crewba Libre",
    lien: "https://youtu.be/7jT-Qx0_3AM",
  },
  {
    titre: "Art",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/7v4TEmImHjk",
  },
  {
    titre: "Dernier refrain",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/zBOmN52SQjY",
  },
  {
    titre: "GR clip",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/86RAIpz7YJE",
  },
  {
    titre: "Double V",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/4-QBzUJfzyE",
  },
  {
    titre: "Crew",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/wCDZSVwy7oQ",
  },
  {
    titre: "Agent Noir pt.2 - Glacial",
    auteur: "Piña Crewlada",
    lien: "https://youtu.be/vNAXvUkWWK8",
  },
  {
    titre: "Youyou",
    auteur: "Tabascrew",
    lien: "https://youtu.be/O1HUrOx_rMM",
  },
  {
    titre: "Dernière chance",
    auteur: "Tabascrew",
    lien: "https://youtu.be/g6FrhgFA50w",
  },
  {
    titre: "Chasse",
    auteur: "Tabascrew",
    lien: "https://youtu.be/GQsxa8brZyQ",
  },
  {
    titre: "DOSE (DiscoZiak)",
    auteur: "Tabascrew",
    lien: "https://youtu.be/dgb-bBgjSKU",
  },
  {
    titre: "Agent Noir",
    auteur: "Tabascrew",
    lien: "https://youtu.be/Et8p_SpoT1A",
  },
  {
    titre: "Fleurs",
    auteur: "Tiramicrew",
    lien: "https://youtu.be/aYuuKqbZMXU",
  },
];


// Musiques ASINT (assez de contenu, donc séparé)
const musiquesASINT: MusicItem[] = [
  {
    titre: "Couleur lilas",
    auteur: "Vegas",
    lien: "https://m.youtube.com/watch?v=GsTuLWvXFyA",
  },
  {
    titre: "ASSOLYMPIADES",
    auteur: "Kentucky",
    lien: "https://youtu.be/GYsS66ci40I?is=isLDYIsM0q3S1CFr",
  },
  {
    titre: "Wesh c’est le WES",
    auteur: "Kentucky",
    lien: "https://youtu.be/fKj7onFRybQ?is=7_umgM2WT7tqRgp7",
  },
  {
    titre: "WES!",
    auteur: "Vegas",
    lien: "https://youtu.be/wqO8gsbAqWU?is=950Wl-W0Dy8AgVoG",
  },
  {
    titre: "Chope on Ice",
    auteur: "Kentucky",
    lien: "https://youtu.be/JX8SEArb298?is=nRhw0l7L2RkvXwqM",
  },
  {
    titre: "Je suis ASINT - Cantun, Zaza",
    auteur: "Jackass",
    lien: "https://youtu.be/aKFIRhEiNns?list=RDaKFIRhEiNns",
  },
  {
    titre: "Ça vient d'où",
    auteur: "Kenobi",
    lien: "/musiques/RapCartel2025.mp3",
  },
  {
    titre: "FIAK x Angèle",
    auteur: "Jackass",
    lien: "https://youtu.be/OANEvCbdpnw",
  },
  {
    titre: "Jackass retourne l'INT",
    auteur: "Jackass",
    lien: "https://youtu.be/soatTPR7qEY",
  },
  {
    titre: "Son de campagne",
    auteur: "Jackass",
    lien: "https://youtu.be/QDiECOgsdxw?t=253",
  },
  {
    titre: "J'me tire",
    auteur: "Dickens",
    lien: "https://youtu.be/EVu9bWH4RB4",
  },
  {
    titre: "Trailer soirée Youyou",
    auteur: "Dickens",
    lien: "https://youtu.be/y_QHv2QjsKk?t=888",
  },
  {
    titre: "ASINT toute la life",
    auteur: "Kenobi",
    lien: "https://youtu.be/iOrXN0eCpLc",
  },
  {
    titre: "RS 2",
    auteur: "Kenobi",
    lien: "/musiques/RS2.mp3",
  },
  {
    titre: "Kenobi recherché (TRAILER WES)",
    auteur: "Kenobi",
    lien: "https://youtu.be/c-bHsibrfiI",
  },
  {
    titre: "Flou",
    auteur: "Azteque",
    lien: "https://youtu.be/Zu6fNWbgmu0",
  },
  {
    titre: "J'suis un moby",
    auteur: "Mobydick",
    lien: "https://www.youtube.com/watch?v=2LqzNoOh1f8&list=RD2LqzNoOh1f8&start_radio=1",
  },
  {
    titre: "Tié un moby",
    auteur: "Mobydick",
    lien: "https://www.youtube.com/watch?v=SInYhCZwA5Y",
  },
];

// Données des catégories avec toutes les informations
const categoriesData: CategoriesData = {
  bde: {
    id: "bde",
    color: "navy",
    link: "https://bde-imtbs-tsp.fr/fr/",
    displayName: "BDE et Listes",
    musics: musiquesBDE,
  },
  
  intv: {
    id: "intv",
    color: "#e70101",
    link: null,
    displayName: "INTv",
    musics: musiquesINTv,
  },
  

  bpm: {
    id: "bpm",
    color: "black",
    link: null,
    displayName: "BPM",
    musics: [
      {
        titre: "26BPM",
        auteur: "26 BPM",
        lien: "/musiques/26BPM.mp3",
      },
      {
        titre: "25BPMTRC",
        auteur: "25 BPM",
        lien: "https://soundcloud.com/glarev/bpm?utm_source=clipboard&utm_medium=text&utm_campaign=social_sharing",
      },
    ],
  },
  asint: {
    id: "asint",
    color: "rgb(255, 14, 115)",
    link: null,
    displayName: "ASINT",
    musics: musiquesASINT,
  },
  bda: {
    id: "bda",
    color: "#ff0000",
    link: null,
    displayName: "BDA",
    musics: [
      {
        titre: "BDA pas RagINT",
        auteur: "BDA",
        lien: "https://youtu.be/f8zVmyi5_uI",
      },
      {
        titre: "Rock your Boris",
        auteur: "BDA",
        lien: "https://youtu.be/muliNTZdAhI",
      },
      {
        titre: "Apéro",
        auteur: "Hypnøs",
        lien: "https://youtu.be/pCYUGATITmM",
      },
      {
        titre: "Son billevesé",
        auteur: "Irkall",
        lien: "https://youtu.be/FT49SdVhYko?list=RDFT49SdVhYko",
      },
      {
        titre: "J'aime la bite",
        auteur: "Horus",
        lien: "https://youtu.be/FrkyVm9G7jE?list=RDFrkyVm9G7jE",
      },
    ],
  },
  minet: {
    id: "minet",
    color: "#22CBEE",
    link: null,
    displayName: "MiNET",
    musics: [
      {
        titre: "MiNET FR4",
        auteur: "MiNET",
        lien: "https://soundcloud.com/glarev/minetfr4?utm_source=clipboard&utm_medium=text&utm_campaign=social_sharing",
      },
    ],
  },
  secret: {
    id: "secret",
    color: "rgb(217, 189, 28)",
    link: null,
    displayName: "Secret",
    musics: [
      {
        titre: "Rap des Tenture - Nathan B",
        auteur: "HYDRA",
        lien: "https://youtu.be/D-kjCbLjEO0?t=1212",
      },
      {
        titre: "Drill Gustave",
        auteur: "HYDRA",
        lien: "/musiques/Drill_Gustave.mp4",
      },
    ],
  },
  absinthe: {
    id: "absinthe",
    color: "green",
    link: null,
    displayName: "AbsINThe",
    musics: [
      {
        titre: "Destination Intronisation",
        auteur: "Artisans",
        lien: "https://youtu.be/rkwxLibDjAw?is=sINvdb7lezusf2CR",
      },
      {
        titre: "VVP like U",
        auteur: "Artisans",
        lien: "https://youtu.be/Bu-LDwFjdy8?is=Os3E3DJ9BY152Qwz",
      },
      {
        titre: "Intronise",
        auteur: "Les Artistes",
        lien: "/musiques/Intronise.mp4",
      }
    ],
  },
  autre_bde: {
    id: "autre_bde",
    color: "rgb(49, 49, 49)",
    link: null,
    displayName: "Autre BDE",
    musics: [],
  },
  autre_assos: {
    id: "autre_assos",
    color: "rgb(49, 49, 49)",
    link: null,
    displayName: "Autre Associations",
    musics: [],
  },
};

// Compatibilité avec l'ancien format (pour la transition)
const musicData = Object.fromEntries(
  Object.entries(categoriesData).map(([key, category]) => [
    key,
    category.musics,
  ]),
);
export default categoriesData;
export { musicData, SECRET_PASSWORD, featuredMusic, featuredMusic2 };
