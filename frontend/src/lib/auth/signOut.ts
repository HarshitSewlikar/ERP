import { api, LOGOUT_URL } from '../api/client'
import { setAccessToken } from '../api/tokenStore'
import { queryClient } from '../queryClient'

/** Ends the session on the server (refresh token blacklisted, sid revoked), then here. */
export async function signOut(): Promise<void> {
  try {
    await api.post(LOGOUT_URL)
  } catch {
    // The server may already consider the session over; it ends here either way.
  }
  setAccessToken(null)
  queryClient.clear()
}
