import { QueryClient } from '@tanstack/react-query'

/** One cache for the app. Query keys carry the session (sid, unit, year); a switch or sign-out clears it. */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, refetchOnWindowFocus: false },
    mutations: { retry: false },
  },
})
