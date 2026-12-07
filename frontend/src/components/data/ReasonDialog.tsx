import { useId, useState } from 'react'

import { useToast } from '../../components/feedback/useToast'
import { Button, TextField } from '../form'
import { Dialog } from './Dialog'

/** The reason every admin write must carry, collected in the app rather than a browser prompt. */
export function ReasonDialog({
  title,
  onClose,
  onConfirm,
}: {
  title: string
  onClose: () => void
  onConfirm: (reason: string) => void
}) {
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  const { toast } = useToast()
  const formId = useId()
  return (
    <Dialog title={title} onClose={onClose}>
      <form
        id={formId}
        className="space-y-3"
        onSubmit={(event) => {
          event.preventDefault()
          const text = reason.trim()
          if (text.length < 3) {
            setError('Give a reason of at least 3 characters.')
            return
          }
          setError('')
          onConfirm(text)
          toast('Saved.', 'success')
        }}
      >
        <TextField
          label="Reason"
          value={reason}
          error={error}
          hint={error ? undefined : 'At least 3 characters.'}
          required
          onChange={(event) => setReason(event.target.value)}
        />
      </form>
      <div className="mt-4 flex justify-end gap-2">
        <Button type="button" variant="secondary" onClick={onClose}>
          Cancel
        </Button>
        <Button
          type="submit"
          form={formId}
          variant="primary"
          disabled={reason.trim().length < 3}
        >
          Confirm
        </Button>
      </div>
    </Dialog>
  )
}
