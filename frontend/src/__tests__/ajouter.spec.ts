import { createApp, nextTick } from 'vue'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import Ajouter from '@/views/Ajouter.vue'
import { StatutOrganisation, TypeOrganisation, type Organisation } from '@/types'

function org(id: number, nom: string, type: TypeOrganisation, parent_id: number | null = null): Organisation {
  return {
    id, nom, type, parent_id,
    lien: null, logo: null, status: StatutOrganisation.PUBLIC, color: null,
    date_creation: '2023-10-26T10:00:00Z', date_suppression: null,
  }
}

const ORGS = [
  org(1, 'BDE et Listes', TypeOrganisation.ASSOCIATION),
  org(3, 'BPM', TypeOrganisation.CLUB, 1),
  org(8, 'Irkall', TypeOrganisation.LISTE, 1),
]
vi.mock('@/utils/organisations', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/utils/organisations')>()),
  loadOrganisations: () => Promise.resolve(ORGS),
}))

let root: HTMLElement
let unmount = () => {}

async function mountPage() {
  root = document.createElement('div')
  document.body.appendChild(root)
  const router = createRouter({ history: createMemoryHistory(), routes: [{ path: '/', component: Ajouter }] })
  const app = createApp(Ajouter).use(router)
  app.mount(root)
  unmount = () => app.unmount()
  await flush()
}

const flush = async () => {
  await new Promise((resolve) => setTimeout(resolve))
  await nextTick()
}

const labels = () => [...root.querySelectorAll('label, span[id="ajout-cover"]')].map((el) => el.textContent?.trim())

async function type(selector: string, value: string) {
  const input = root.querySelector<HTMLInputElement>(selector)!
  input.value = value
  input.dispatchEvent(new Event('input'))
  await flush()
}

async function chooseOrganisation(nom: string) {
  const input = root.querySelector<HTMLInputElement>('[role="combobox"]')!
  input.dispatchEvent(new Event('focus'))
  await flush()
  const option = [...root.querySelectorAll('[role="option"]')].find((li) => li.textContent?.includes(nom))!
  option.dispatchEvent(new MouseEvent('mousedown'))
  await flush()
}

afterEach(() => {
  unmount()
  root.remove()
})

describe('page Ajouter', () => {
  it('fait apparaître les champs un par un', async () => {
    await mountPage()
    expect(labels()).toEqual(['Titre du son (obligatoire)'])

    await type('#ajout-titre', 'Mon son')
    expect(labels()).toEqual(['Titre du son (obligatoire)', 'Organisation (obligatoire)'])

    // Asso et clubs en gras avec leur type, listes en normal
    const input = root.querySelector<HTMLInputElement>('[role="combobox"]')!
    input.dispatchEvent(new Event('focus'))
    await flush()
    const options = [...root.querySelectorAll('[role="option"]')].map((li) => li.textContent?.replace(/\s+/g, ' ').trim())
    expect(options).toEqual(['BDE et ListesAsso', 'BPMClub']) // nom + mention du type
    expect(root.querySelector('[role="option"] .font-bold')?.textContent).toBe('BDE et Listes')

    await chooseOrganisation('BDE et Listes')
    expect(labels()).toEqual(['Titre du son (obligatoire)', 'Organisation (obligatoire)', 'Liste (facultatif)', 'Source du morceau (obligatoire)'])
    expect(root.querySelector('button[type="submit"]')).toBeNull()

    await type('#ajout-lien', 'https://www.youtube.com/watch?v=abc')
    expect(labels()).toContain('Cover (facultative)')
    expect(root.querySelector('button[type="submit"]')).not.toBeNull()

    // Effacer un champ ne referme pas les étapes déjà ouvertes
    await type('#ajout-titre', '')
    expect(labels()).toContain('Cover (facultative)')
  })

  it("pas de champ mandat pour un club qui n'en a pas", async () => {
    await mountPage()
    await type('#ajout-titre', 'Mon son')
    await chooseOrganisation('BPM')
    expect(labels()).toEqual(['Titre du son (obligatoire)', 'Organisation (obligatoire)', 'Source du morceau (obligatoire)'])
  })
})
