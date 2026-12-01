import { Link } from 'react-router'

export function NotFound() {
  return (
    <main className="mx-auto max-w-md space-y-3 px-4 py-16 text-center">
      <h1 className="text-lg font-semibold">This page does not exist</h1>
      <Link to="/" className="text-teal-700 underline dark:text-teal-400">
        Go to the start page
      </Link>
    </main>
  )
}
