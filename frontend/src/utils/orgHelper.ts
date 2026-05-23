import type { Organisation } from '@/types'

/**
 * Trouve le nom d'une organisation dans une liste via son ID
 */
export const getNomByOrgId = (orgs: Organisation[], orgId: number | string | undefined): string => {
  if (!orgId) return 'Inconnu'
  
  // Conversion en nombre si c'est une string
  const id = typeof orgId === 'string' ? parseInt(orgId) : orgId
  
  const org = orgs.find(o => o.id === id)
  return org ? org.nom : 'Inconnu'
}