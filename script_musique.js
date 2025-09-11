fetch('BDD.json')
  .then(response => {
    if (!response.ok) {
      throw new Error('Fichier JSON introuvable');
    }
    return response.json();
  })
  .then(data => {
    const container = document.getElementById('musique-container');
    const categorie = document.getElementById('categorie').textContent.trim();

    if (!data[categorie]) {
      throw new Error('Catégorie non trouvée dans le JSON');
    }

    data[categorie].forEach(musique => {
      const div = document.createElement('div');
      div.classList.add("musique-item");

      // ✅ Choix de l'image
      const imagesrc = (categorie === "INTv")
        ? "public/images/logoINTv.png"
        : `public/images/logo${encodeURIComponent(musique.auteur)}.png`;

      div.innerHTML = `
        <div class="musique-header">
          <img src="${imagesrc}" alt="${musique.auteur}" onerror="this.src='public/images/logo_inconnu.svg'">
          <p>${musique.titre} - ${musique.auteur}</p>
          <button class="toggle-video">▶ Afficher le média</button>
        </div>
        <div class="video-container" style="max-height:0; overflow:hidden; transition:max-height 0.4s ease;">
        </div>
      `;

      const btn = div.querySelector(".toggle-video");
      const videoContainer = div.querySelector(".video-container");

      btn.addEventListener("click", () => {
        if (!videoContainer.querySelector("iframe") &&
            !videoContainer.querySelector("audio") &&
            !videoContainer.querySelector("video")) {

          const media = extractMediaInfo(musique.lien);
          if (media) {
            if (media.type === 'youtube') {
              const iframe = document.createElement("iframe");
              iframe.frameborder="0";
              iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
              iframe.allowFullscreen = true;
              iframe.src = `https://www.youtube.com/embed/${media.id}?rel=0&modestbranding=1`;
              videoContainer.appendChild(iframe);

            } else if (media.type === 'soundcloud') {
              const iframe = document.createElement("iframe");
              iframe.src = `https://w.soundcloud.com/player/?url=${encodeURIComponent(media.url)}&color=%23ff5500&auto_play=false&hide_related=false&show_comments=true&show_user=true&show_reposts=false&visual=true`;
              iframe.frameBorder = "no";
              iframe.allow = "autoplay, encrypted-media";
              videoContainer.appendChild(iframe);

            } else if (media.type === 'mp3') {
              const audio = document.createElement("audio");
              audio.controls = true;
              audio.src = `public/musiques/${media.url}`;
              videoContainer.appendChild(audio);

            } else if (media.type === 'mp4' || media.type === 'mov') {
              const video = document.createElement("video");
              video.controls = true;
              video.style.width = "100%";   // ✅ prend toute la largeur du conteneur
              video.style.maxWidth = "900px"; // ✅ limite max (modifiable selon ton design)
              video.src = `public/musiques/${media.url}`;
              videoContainer.appendChild(video);
            }

            // Lien direct sous le lecteur
            const link = document.createElement('p');
            const directUrl = (media.type === 'youtube' || media.type === 'soundcloud')
              ? media.url
              : `public/musiques/${media.url}`;
            link.innerHTML = `<a href="${directUrl}" target="_blank">Ouvrir directement</a>`;
            videoContainer.appendChild(link);

          } else {
            videoContainer.innerHTML = `<p style="color:red; text-align:center;">Lien média invalide</p>`;
          }
        }

        // Toggle déroulement
        if (videoContainer.style.maxHeight === "0px" || !videoContainer.style.maxHeight) {
          videoContainer.style.maxHeight = "850px";  // fixe
          btn.textContent = "▼ Masquer le média";
        } else {
          videoContainer.style.maxHeight = "0";
          btn.textContent = "▶ Afficher le média";
        }
      });

      container.appendChild(div);
    });
  })
  .catch(error => {
    console.error('Erreur lors du chargement :', error);
  });


function extractMediaInfo(url) {
  try {
    const lowerUrl = url.toLowerCase();

    // 🎥 Cas YouTube
    if (url.includes('youtube.com') || url.includes('youtu.be')) {
      const parsed = new URL(url);
      let videoId = null;

      if (parsed.hostname.includes('youtu.be')) {
        videoId = parsed.pathname.slice(1);
      } else if (parsed.searchParams.get('v')) {
        videoId = parsed.searchParams.get('v');
      } else if (parsed.pathname.startsWith('/embed/') || parsed.pathname.startsWith('/shorts/')) {
        videoId = parsed.pathname.split('/')[2];
      }

      // ✅ Nettoyage : enlever tout paramètre comme ?list=... ou ?t=...
      if (videoId) {
        videoId = videoId.split('?')[0];
        videoId = videoId.split('&')[0];
      }

      return videoId
        ? { type: 'youtube', id: videoId, url: `https://www.youtube.com/watch?v=${videoId}` }
        : null;
    }

    // 🎵 Cas SoundCloud
    if (url.includes('soundcloud.com')) {
      return { type: 'soundcloud', url: url };
    }

    // 🎧 Cas MP3 local
    if (lowerUrl.endsWith('.mp3')) {
      return { type: 'mp3', url: url };
    }

    // 🎬 Cas MP4 local
    if (lowerUrl.endsWith('.mp4')) {
      return { type: 'mp4', url: url };
    }

    // 🎬 Cas MOV local
    if (lowerUrl.endsWith('.mov')) {
      return { type: 'mov', url: url };
    }

    return null; // format inconnu
  } catch (e) {
    return null;
  }
}

