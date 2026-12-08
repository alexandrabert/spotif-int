// Libellé du lien externe d'un son (YouTube ou SoundCloud)
export function externalLinkLabel(url: string | null | undefined): string {
  try {
    const host = new URL(url ?? '').hostname.toLowerCase()
    if (host === 'soundcloud.com' || host.endsWith('.soundcloud.com')) return 'Écouter sur SoundCloud'
  } catch {
    /* lien invalide : libellé par défaut */
  }
  return 'Regarder sur YouTube'
}
