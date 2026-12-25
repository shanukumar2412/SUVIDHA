import {
  BrowserRouter,
  Routes,
  Route,
  Link,
  useParams,
} from 'react-router-dom'

import LandingPage from './pages/LandingPage'

function LoginPage() {
  const { role } = useParams()

  const roleName =
    role === 'officer'
      ? 'Municipal Officer'
      : role === 'worker'
        ? 'Field Worker'
        : 'Citizen'

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-6">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-lg">
        <h1 className="text-3xl font-bold text-emerald-700">SUVIDHA</h1>

        <h2 className="mt-6 text-2xl font-bold">{roleName} Login</h2>

        <p className="mt-3 text-slate-600">
          The {roleName.toLowerCase()} portal is being developed.
        </p>

        <Link
          to="/"
          className="mt-8 inline-block rounded-lg bg-emerald-600 px-6 py-3 font-semibold text-white hover:bg-emerald-700"
        >
          Back to Home
        </Link>
      </div>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login/:role" element={<LoginPage />} />
        <Route path="*" element={<LandingPage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App