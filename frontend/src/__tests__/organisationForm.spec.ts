import { createApp, nextTick } from 'vue'
import { afterEach, describe, expect, it } from 'vitest'
import OrganisationForm from '@/components/admin/OrganisationForm.vue'
import { StatutOrganisation, TypeOrganisation as T, type Organisation } from '@/types'

function org(id: number, nom: string, type: T, parent_id: number | null = null): Organisation {
  return {
    id, nom, type, parent_id,
    lien: null, logo: null, status: StatutOrganisation.PUBLIC, color: null,
    date_creation: '2023-10-26T10:00:00Z', date_suppression: null,
  }
}

const ORGS = [
  org(1, 'BDE et Listes', T.ASSOCIATION),
  org(2, 'INTv', T.CLUB, 1),
  org(3, 'BPM', T.CLUB, 1),
  org(4, 'ASINT', T.ASSOCIATION),
  org(5, 'MiNET', T.ASSOCIATION),
  org(8, 'Irkall', T.LISTE, 1),
  org(9, 'Pinia Crewlada', T.CREW, 2),
  org(12, 'Mandat MiNET', T.MANDAT, 5),
]
const byName = (nom: string) => ORGS.find((o) => o.nom === nom)!

let root: HTMLElement
let unmount = () => {}
afterEach(() => {
  unmount()
  root.remove()
})

const flush = async () => {
  await new Promise((resolve) => setTimeout(resolve))
  await nextTick()
}

async function mountForm(parent: Organisation | null = null) {
  root = document.createElement('div')
  document.body.appendChild(root)
  const app = createApp(OrganisationForm, { organisations: ORGS, parent })
  app.mount(root)
  unmount = () => app.unmount()
  await flush()
}

async function chooseParent(nom: string) {
  root.querySelector<HTMLInputElement>('[role="combobox"]')!.dispatchEvent(new Event('focus'))
  await flush()
  const option = [...root.querySelectorAll('[role="option"]')].find((li) => li.textContent?.includes(nom))!
  option.dispatchEvent(new MouseEvent('mousedown'))
  await flush()
}

const typeSelect = () => root.querySelector<HTMLSelectElement>('select')!
const options = () => [...typeSelect().options].map((o) => o.value)
const hasLogoField = () => root.textContent!.includes('Ajouter un logo')

describe('formulaire de la modération : assos et clubs', () => {
  it('sans parent : asso ou club, avec logo', async () => {
    await mountForm()
    expect(options()).toEqual([T.ASSOCIATION, T.CLUB])
    expect(hasLogoField()).toBe(true)
  })

  it('rattaché à une asso : seulement un club', async () => {
    await mountForm()
    await chooseParent('BDE et Listes')
    expect(options()).toEqual([T.CLUB])
    expect(hasLogoField()).toBe(true)
  })

  it('seules les assos peuvent être parentes', async () => {
    await mountForm()
    root.querySelector<HTMLInputElement>('[role="combobox"]')!.dispatchEvent(new Event('focus'))
    await flush()
    const noms = [...root.querySelectorAll('[role="option"]')].map((li) => li.textContent)
    expect(noms.some((n) => n?.includes('INTv') || n?.includes('Irkall'))).toBe(false)
  })
})

describe("formulaire de la page d'une asso / d'un club", () => {
  it('BDE : liste de campagne par défaut, avec logo, sans choix du parent', async () => {
    await mountForm(byName('BDE et Listes'))
    expect(root.querySelector('[role="combobox"]')).toBeNull()
    expect(options()).toEqual([T.LISTE, T.MANDAT])
    expect(typeSelect().value).toBe(T.LISTE)
    expect(hasLogoField()).toBe(true)
  })

  it('ASINT (rien encore) : liste par défaut ; MiNET (que des mandats) : mandat', async () => {
    await mountForm(byName('ASINT'))
    expect(typeSelect().value).toBe(T.LISTE)
    unmount()
    root.remove()
    await mountForm(byName('MiNET'))
    expect(typeSelect().value).toBe(T.MANDAT)
    expect(hasLogoField()).toBe(true)
  })

  it('INTv : crew par défaut, sans logo', async () => {
    await mountForm(byName('INTv'))
    expect(options()).toEqual([T.CREW, T.MANDAT])
    expect(typeSelect().value).toBe(T.CREW)
    expect(hasLogoField()).toBe(false)
  })

  it('autre club : mandat, sans logo', async () => {
    await mountForm(byName('BPM'))
    expect(typeSelect().value).toBe(T.MANDAT)
    expect(hasLogoField()).toBe(false)
  })
})
