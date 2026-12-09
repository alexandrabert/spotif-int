import { describe, expect, it } from 'vitest'
import { vedetteQueue } from '@/utils/queues'
import { musique } from '@/__tests__/factories'

const ids = (list: { id: number }[]) => list.map((track) => track.id)

describe('vedetteQueue', () => {
  const vedettes = [musique(1), musique(2)]
  const recent = [musique(5), musique(2), musique(4), musique(3)]

  it('commence par la vedette choisie, puis l’autre vedette, puis les derniers ajouts', () => {
    expect(ids(vedetteQueue(vedettes[1]!, vedettes, recent))).toEqual([2, 1, 5, 4, 3])
  })

  it('ne répète pas une vedette déjà présente dans les derniers ajouts', () => {
    const queue = ids(vedetteQueue(vedettes[0]!, vedettes, recent))
    expect(queue).toEqual([1, 2, 5, 4, 3])
    expect(new Set(queue).size).toBe(queue.length)
  })

  it('fonctionne sans derniers ajouts', () => {
    expect(ids(vedetteQueue(vedettes[0]!, vedettes, []))).toEqual([1, 2])
  })
})
