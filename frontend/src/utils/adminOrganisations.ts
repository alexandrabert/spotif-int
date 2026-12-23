/** Actions des admins sur les organisations (modération et page d'une asso / d'un club). */
import { StatutOrganisation, type Organisation } from '@/types'
import { apiFetch } from '@/utils/api'
import { apiErrorMessage } from '@/stores/playlists'
import { canHaveLogo } from '@/utils/organisations'

export const LOGO_ACCEPT = '.svg,.png,.jpg,.jpeg,.webp'

async function send(path: string, init: RequestInit): Promise<Organisation> {
  const res = await apiFetch(path, init)
  if (!res.ok) throw new Error(await apiErrorMessage(res))
  return res.json()
}

export async function loadAllOrganisations(): Promise<Organisation[]> {
  const res = await apiFetch('/organisations/all-org')
  if (!res.ok) throw new Error(await apiErrorMessage(res))
  return res.json()
}

/** Remplace le logo ; renvoie le nouveau chemin. */
export async function uploadLogo(org: Organisation, file: File): Promise<string | null> {
  const form = new FormData()
  form.append('logo_file', file)
  return (await send(`/organisations/${org.id}/logo`, { method: 'PUT', body: form })).logo
}

export async function setStatus(org: Organisation, status: StatutOrganisation): Promise<void> {
  await send(`/organisations/${org.id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status }),
  })
  org.status = status
}

/** Après l'élection : la liste gagnante devient le mandat de son asso. */
export async function elire(org: Organisation): Promise<void> {
  org.type = (await send(`/organisations/${org.id}/elire`, { method: 'POST' })).type
}

export function hasOwnLogo(org: Organisation, all: Organisation[]): boolean {
  const parent = all.find((o) => o.id === org.parent_id)
  return canHaveLogo(org.type, parent?.type ?? null)
}
