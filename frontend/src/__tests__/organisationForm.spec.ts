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
  org(4, 'ASINT', T.ASSOCIATION),
  org(8, 'Irkall', T.LISTE, 1),
  org(9, 'Pinia Crewlada', T.CREW, 2),
]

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

async function mountForm() {
  root = document.createElement('div')
  document.body.appendChild(root)
  const app = createApp(OrganisationForm, { organisations: ORGS })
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

describe("formulaire d'ajout d'organisation", () => {
  it('propose asso ou club sans parent, avec logo', async () => {
    await mountForm()
    expect(options()).toEqual([T.ASSOCIATION, T.CLUB])
    expect(hasLogoField()).toBe(true)
  })

  it('sous le BDE : liste par défaut, avec logo', async () => {
    await mountForm()
    await chooseParent('BDE et Listes')
    expect(typeSelect().value).toBe(T.LISTE)
    expect(hasLogoField()).toBe(true)
  })

  it("sous INTv : crew par défaut, sans logo", async () => {
    await mountForm()
    await chooseParent('INTv')
    expect(options()).toEqual([T.CREW, T.MANDAT])
    expect(typeSelect().value).toBe(T.CREW)
    expect(hasLogoField()).toBe(false)
  })

  it('sous une autre asso : mandat par défaut, sans logo', async () => {
    await mountForm()
    await chooseParent('ASINT')
    expect(typeSelect().value).toBe(T.MANDAT)
    expect(hasLogoField()).toBe(false)
  })

  it('seuls les assos et clubs peuvent être parents', async () => {
    await mountForm()
    root.querySelector<HTMLInputElement>('[role="combobox"]')!.dispatchEvent(new Event('focus'))
    await flush()
    const noms = [...root.querySelectorAll('[role="option"]')].map((li) => li.textContent)
    expect(noms.some((n) => n?.includes('Irkall') || n?.includes('Pinia'))).toBe(false)
  })
})
