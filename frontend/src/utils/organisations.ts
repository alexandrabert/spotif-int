// Arbre des organisations (3 niveaux max) : association › club / liste / mandat › mandat
// Mêmes règles que le backend (services/organisations.py)
import { apiFetch, apihost } from '@/utils/api'
import { TypeOrganisation, type Organisation } from '@/types'

/**
 * Cache des organisations : chaque organisation n'est demandée qu'une seule fois
 * à l'API, même si 20 cartes de sons l'affichent en même temps.
 * (On garde la promesse, donc les appels simultanés partagent la même requête.)
 */
const byIdCache = new Map<number, Promise<Organisation>>()

export function getOrganisation(id: number): Promise<Organisation> {
  let pending = byIdCache.get(id)
  if (!pending) {
    pending = fetch(`${apihost}/organisations/${id}`).then((response) => {
      if (!response.ok) throw new Error(`Organisation ${id} introuvable (${response.status})`)
      return response.json() as Promise<Organisation>
    })
    // En cas d'erreur, on retire du cache pour pouvoir réessayer plus tard
    pending.catch(() => byIdCache.delete(id))
    byIdCache.set(id, pending)
  }
  return pending
}

export const TYPE_LABELS: Record<TypeOrganisation, string> = {
  [TypeOrganisation.ASSOCIATION]: 'Asso',
  [TypeOrganisation.CLUB]: 'Club',
  [TypeOrganisation.LISTE]: 'Liste',
  [TypeOrganisation.MANDAT]: 'Mandat',
  [TypeOrganisation.CREW]: 'Crew',
}

export const PATH_SEPARATOR = ' › '

/**
 * Mêmes règles que le backend (services/organisations.py) : assos, clubs, listes et mandats d'asso
 * (listes élues) ont un logo ; les mandats de club et les crews affichent celui de leur parent.
 */
export function canHaveLogo(type: TypeOrganisation, parentType: TypeOrganisation | null): boolean {
  if (type === TypeOrganisation.MANDAT) return parentType === TypeOrganisation.ASSOCIATION
  return type !== TypeOrganisation.CREW
}

// Organisations publiques (même sans son), chargées une seule fois par session
let allCache: Promise<Organisation[]> | null = null

export function loadOrganisations(): Promise<Organisation[]> {
  allCache ??= apiFetch('/organisations/choix')
    .then((res) => {
      if (!res.ok) throw new Error(`Erreur ${res.status}`)
      return res.json() as Promise<Organisation[]>
    })
    .catch((error) => {
      allCache = null // on réessaiera au prochain appel
      throw error
    })
  return allCache
}

export function indexById(orgs: Organisation[]): Map<number, Organisation> {
  return new Map(orgs.map((org) => [org.id, org]))
}

/** Parents de `org`, de la racine au parent direct. */
export function ancestors(org: Organisation, byId: Map<number, Organisation>): Organisation[] {
  const chain: Organisation[] = []
  const seen = new Set([org.id])
  let parent = org.parent_id === null ? undefined : byId.get(org.parent_id)
  while (parent && !seen.has(parent.id)) {
    chain.unshift(parent)
    seen.add(parent.id)
    parent = parent.parent_id === null ? undefined : byId.get(parent.parent_id)
  }
  return chain
}

/** « BDE et Listes › Irkall » */
export function orgPath(org: Organisation, byId: Map<number, Organisation>): string {
  return [...ancestors(org, byId), org].map((o) => o.nom).join(PATH_SEPARATOR)
}

// Ordre des sous-organisations : clubs, mandats (le plus récent d'abord), puis listes de campagne
const TYPE_ORDER = [TypeOrganisation.ASSOCIATION, TypeOrganisation.CLUB, TypeOrganisation.MANDAT, TypeOrganisation.LISTE, TypeOrganisation.CREW]

export function compareSiblings(a: Organisation, b: Organisation): number {
  return (
    TYPE_ORDER.indexOf(a.type) - TYPE_ORDER.indexOf(b.type) ||
    (a.type === TypeOrganisation.CLUB ? 0 : b.date_creation.localeCompare(a.date_creation)) ||
    a.nom.localeCompare(b.nom, 'fr')
  )
}

export function childrenOf(parentId: number, orgs: Organisation[]): Organisation[] {
  return orgs.filter((org) => org.parent_id === parentId).sort(compareSiblings)
}

/** Parcours en profondeur : chaque organisation suivie de ses sous-organisations. */
export function flattenTree(orgs: Organisation[]): { org: Organisation; depth: number }[] {
  const ids = new Set(orgs.map((o) => o.id))
  // Parent masqué ou supprimé : l'organisation est affichée comme une racine
  const roots = orgs
    .filter((o) => o.parent_id === null || !ids.has(o.parent_id))
    .sort((a, b) => a.nom.localeCompare(b.nom, 'fr'))
  const result: { org: Organisation; depth: number }[] = []
  const visit = (org: Organisation, depth: number) => {
    result.push({ org, depth })
    if (depth < 3) childrenOf(org.id, orgs).forEach((child) => visit(child, depth + 1))
  }
  roots.forEach((root) => visit(root, 0))
  return result
}

/** Pour la recherche : minuscules et sans accents (« hypnøs » → « hypnos »). */
export function normalize(text: string): string {
  return text
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/ø/gi, 'o')
    .toLowerCase()
    .trim()
}
