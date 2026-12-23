import { createApp, nextTick } from 'vue'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import ModifOrganisation from '@/views/admin/ModifOrganisation.vue'
import { StatutOrganisation, TypeOrganisation as T, type Organisation } from '@/types'

function org(id: number, nom: string, type: T, parent_id: number | null = null, date = '2025-10-01T00:00:00Z'): Organisation {
  return {
    id, nom, type, parent_id,
    lien: null, logo: null, status: StatutOrganisation.PUBLIC, color: null,
    date_creation: date, date_suppression: null,
  }
}

const ORGS = () => [
  org(1, 'BDE et Listes', T.ASSOCIATION),
  org(2, 'INTv', T.CLUB, 1),
  org(6, 'Lycan', T.MANDAT, 1, '2025-10-01T00:00:00Z'),
  org(7, 'Hypnøs', T.LISTE, 1, '2026-10-01T00:00:00Z'),
  org(8, 'Irkall', T.LISTE, 1, '2026-10-01T00:00:00Z'),
  org(9, 'Pinia Crewlada', T.CREW, 2),
]

const elire = vi.fn(async (o: Organisation) => void (o.type = T.MANDAT))
vi.mock('@/utils/adminOrganisations', async (importOriginal) => ({
  ...(await importOriginal<typeof import('@/utils/adminOrganisations')>()),
  loadAllOrganisations: () => Promise.resolve(ORGS()),
  elire: (o: Organisation) => elire(o),
}))
vi.mock('@/utils/dialog', () => ({ confirmDialog: () => Promise.resolve(true), errorDialog: vi.fn() }))

let root: HTMLElement
let unmount = () => {}
afterEach(() => {
  unmount()
  root.remove()
})

const flush = async () => {
  for (let i = 0; i < 3; i++) {
    await new Promise((resolve) => setTimeout(resolve))
    await nextTick()
  }
}

async function mountPage(id: number) {
  root = document.createElement('div')
  document.body.appendChild(root)
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: '/moderation/organisation/:id', component: ModifOrganisation }, { path: '/:p(.*)*', component: { template: '<div/>' } }],
  })
  await router.push(`/moderation/organisation/${id}`)
  const app = createApp(ModifOrganisation).use(router)
  app.mount(root)
  unmount = () => app.unmount()
  await flush()
}

const section = (title: string) =>
  [...root.querySelectorAll('section')].find((s) => s.querySelector('h2')?.textContent?.includes(title))
const names = (title: string) =>
  [...(section(title)?.querySelectorAll('.font-bold.txt-m') ?? [])].map((el) => el.textContent?.trim())

describe("page d'une asso", () => {
  it('sépare les listes de campagne et les mandats', async () => {
    await mountPage(1)
    expect(names('Listes de campagne')).toEqual(['Hypnøs', 'Irkall'])
    expect(names('Mandats')).toEqual(['Lycan'])
    expect(root.textContent).not.toContain('INTv') // les clubs restent dans la modération
  })

  it("l'admin choisit la liste qui devient le mandat", async () => {
    await mountPage(1)
    const irkall = [...section('Listes de campagne')!.querySelectorAll('div.flex.items-center')].find((row) =>
      row.textContent?.includes('Irkall'),
    )!
    irkall.querySelector<HTMLButtonElement>('button.btn-primary')!.click()
    await flush()
    expect(elire).toHaveBeenCalledOnce()
    expect(names('Listes de campagne')).toEqual(['Hypnøs'])
    expect(names('Mandats')).toEqual(['Irkall', 'Lycan']) // le plus récent d'abord
  })

  it("page d'INTv : ses crews, sans logo modifiable", async () => {
    await mountPage(2)
    expect(section('Listes de campagne')).toBeUndefined()
    expect(names('Crews')).toEqual(['Pinia Crewlada'])
    expect(section('Crews')!.querySelector('[aria-label^="Changer le logo"]')).toBeNull()
  })
})
