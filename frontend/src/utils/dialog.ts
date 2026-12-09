/**
 * Fenêtres de confirmation et d'erreur communes à toute l'application
 * (remplacent confirm() et alert() du navigateur). Affichées par <ConfirmDialog /> dans App.vue.
 *
 *   if (await confirmDialog({ title: 'Supprimer ?', message: '...', confirmLabel: 'Supprimer', danger: true })) ...
 *   await errorDialog("La suppression a échoué, réessaie plus tard.")
 */
import { reactive } from 'vue'

export interface DialogOptions {
  title: string
  message?: string
  confirmLabel?: string
  cancelLabel?: string
  danger?: boolean
  /** false : un seul bouton (information / erreur) */
  cancellable?: boolean
}

interface DialogState extends DialogOptions {
  open: boolean
  resolve?: (value: boolean) => void
}

export const dialogState = reactive<DialogState>({ open: false, title: '' })

export function confirmDialog(options: DialogOptions): Promise<boolean> {
  dialogState.resolve?.(false) // une seule fenêtre à la fois
  return new Promise((resolve) => {
    Object.assign(dialogState, {
      message: undefined, confirmLabel: 'Confirmer', cancelLabel: 'Annuler', danger: false, cancellable: true,
      ...options, open: true, resolve,
    })
  })
}

export function errorDialog(message: string, title = 'Oups, ça n’a pas marché'): Promise<boolean> {
  return confirmDialog({ title, message, confirmLabel: 'OK', cancellable: false })
}

export function closeDialog(result: boolean) {
  dialogState.open = false
  dialogState.resolve?.(result)
  dialogState.resolve = undefined
}
