// Glisser vers le bas pour fermer : calque de modération et lecteur plein écran.
import { ref } from 'vue'

const CLOSE_DISTANCE = 120 // px glissés vers le bas pour fermer
const CLOSE_SPEED = 0.6 // ou un geste rapide (px/ms)
// On ne commence pas un glissement depuis un élément qui a déjà son propre geste
const INTERACTIVE = 'button, a, input, select, textarea, [data-no-drag]'

export function useDragToClose(onClose: () => void) {
  const offset = ref(0)
  const dragging = ref(false)
  let startY = 0
  let lastY = 0
  let lastTime = 0
  let speed = 0
  let pointerId: number | null = null

  function onPointerDown(event: PointerEvent) {
    if (event.button !== 0 || (event.target as Element).closest(INTERACTIVE)) return
    dragging.value = true
    pointerId = event.pointerId
    startY = lastY = event.clientY
    lastTime = event.timeStamp
    speed = 0
    ;(event.currentTarget as HTMLElement).setPointerCapture(event.pointerId)
  }

  function onPointerMove(event: PointerEvent) {
    if (!dragging.value || event.pointerId !== pointerId) return
    offset.value = Math.max(0, event.clientY - startY) // uniquement vers le bas
    const dt = event.timeStamp - lastTime
    if (dt > 0) speed = (event.clientY - lastY) / dt
    lastY = event.clientY
    lastTime = event.timeStamp
  }

  function onPointerUp(event: PointerEvent) {
    if (!dragging.value || event.pointerId !== pointerId) return
    dragging.value = false
    pointerId = null
    if (offset.value > CLOSE_DISTANCE || speed > CLOSE_SPEED) onClose()
    else offset.value = 0 // revient en place
  }

  const handlers = {
    pointerdown: onPointerDown,
    pointermove: onPointerMove,
    pointerup: onPointerUp,
    pointercancel: onPointerUp,
  }

  return { offset, dragging, handlers }
}
