import {
  ArrowRight,
  Building2,
  MapPin,
  ShieldCheck,
  Users,
  HardHat,
  UserRound,
} from 'lucide-react'
import { Link } from 'react-router-dom'

const roles = [
  {
    title: 'Citizen',
    description:
      'Report civic problems, locate nearby issues and track your complaints.',
    icon: UserRound,
    path: '/login/citizen',
    color: 'bg-blue-100 text-blue-700',
  },
  {
    title: 'Municipal Officer',
    description:
      'Monitor complaints, analyse problem hotspots and assign municipal work.',
    icon: Building2,
    path: '/login/officer',
    color: 'bg-emerald-100 text-emerald-700',
  },
  {
    title: 'Field Worker',
    description:
      'View assigned tasks, update work progress and submit completion evidence.',
    icon: HardHat,
    path: '/login/worker',
    color: 'bg-orange-100 text-orange-700',
  },
]

function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Navigation */}
      <header className="border-b border-slate-200 bg-white">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Link to="/" className="flex items-center gap-3">
            <div className="rounded-xl bg-emerald-600 p-2 text-white">
              <MapPin size={25} />
            </div>

            <div>
              <h1 className="text-2xl font-bold tracking-tight">
                SUVIDHA
              </h1>
              <p className="text-xs text-slate-500">
                Smarter Civic Management
              </p>
            </div>
          </Link>

          <div className="hidden items-center gap-8 md:flex">
            <a href="#about" className="text-sm text-slate-600 hover:text-emerald-600">
              About
            </a>
            <a href="#features" className="text-sm text-slate-600 hover:text-emerald-600">
              Features
            </a>
            <a href="#portals" className="text-sm text-slate-600 hover:text-emerald-600">
              Portals
            </a>
          </div>

          <Link
            to="/login/citizen"
            className="rounded-lg bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-700"
          >
            Get Started
          </Link>
        </nav>
      </header>

      {/* Hero */}
      <main>
        <section
          id="about"
          className="mx-auto grid max-w-7xl items-center gap-12 px-6 py-20 md:grid-cols-2 md:py-28"
        >
          <div>
            <div className="mb-6 inline-flex items-center gap-2 rounded-full bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-700">
              <ShieldCheck size={17} />
              AI-powered civic intelligence
            </div>

            <h2 className="text-4xl font-bold leading-tight tracking-tight md:text-6xl">
              Building better cities,
              <span className="text-emerald-600"> together.</span>
            </h2>

            <p className="mt-6 max-w-xl text-lg leading-8 text-slate-600">
              SUVIDHA connects citizens, municipal officers and field workers
              through one intelligent platform to report, prioritise and
              resolve civic problems.
            </p>

            <div className="mt-9 flex flex-wrap gap-4">
              <Link
                to="/login/citizen"
                className="inline-flex items-center gap-2 rounded-lg bg-emerald-600 px-6 py-3 font-semibold text-white transition hover:bg-emerald-700"
              >
                Report a Problem
                <ArrowRight size={18} />
              </Link>

              <a
                href="#features"
                className="rounded-lg border border-slate-300 bg-white px-6 py-3 font-semibold text-slate-700 transition hover:bg-slate-100"
              >
                Explore Platform
              </a>
            </div>
          </div>

          <div className="relative">
            <div className="rounded-3xl border border-emerald-100 bg-white p-6 shadow-xl shadow-emerald-900/5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">
                    Municipal Intelligence
                  </p>
                  <h3 className="mt-1 text-xl font-bold">
                    City Overview
                  </h3>
                </div>
                <div className="rounded-xl bg-emerald-100 p-3 text-emerald-700">
                  <MapPin size={24} />
                </div>
              </div>

              <div className="mt-8 grid grid-cols-2 gap-4">
                <div className="rounded-2xl bg-blue-50 p-5">
                  <p className="text-sm text-blue-700">Citizen Reports</p>
                  <p className="mt-2 text-3xl font-bold text-blue-900">GIS</p>
                </div>

                <div className="rounded-2xl bg-emerald-50 p-5">
                  <p className="text-sm text-emerald-700">Priority Analysis</p>
                  <p className="mt-2 text-3xl font-bold text-emerald-900">AI</p>
                </div>

                <div className="rounded-2xl bg-orange-50 p-5">
                  <p className="text-sm text-orange-700">Workforce</p>
                  <p className="mt-2 text-3xl font-bold text-orange-900">
                    Teams
                  </p>
                </div>

                <div className="rounded-2xl bg-purple-50 p-5">
                  <p className="text-sm text-purple-700">Resolution</p>
                  <p className="mt-2 text-3xl font-bold text-purple-900">
                    Track
                  </p>
                </div>
              </div>

              <div className="mt-5 rounded-xl bg-slate-900 p-5 text-white">
                <div className="flex items-center gap-3">
                  <ShieldCheck className="text-emerald-400" size={25} />
                  <div>
                    <p className="font-semibold">Transparent governance</p>
                    <p className="mt-1 text-sm text-slate-300">
                      From citizen report to verified resolution.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features */}
        <section id="features" className="bg-white py-20">
          <div className="mx-auto max-w-7xl px-6">
            <div className="mx-auto max-w-2xl text-center">
              <p className="font-semibold text-emerald-600">
                ONE CONNECTED PLATFORM
              </p>
              <h2 className="mt-3 text-3xl font-bold md:text-4xl">
                Civic problem solving, reimagined.
              </h2>
              <p className="mt-4 leading-7 text-slate-600">
                Bringing reporting, location intelligence and workforce
                coordination into one workflow.
              </p>
            </div>

            <div className="mt-12 grid gap-6 md:grid-cols-3">
              {[
                {
                  icon: MapPin,
                  title: 'Geospatial Intelligence',
                  description:
                    'Locate complaints, discover hotspots and understand where civic problems occur.',
                },
                {
                  icon: ShieldCheck,
                  title: 'AI-based Prioritisation',
                  description:
                    'Help officers assess urgency using transparent and explainable priority factors.',
                },
                {
                  icon: Users,
                  title: 'Workforce Coordination',
                  description:
                    'Connect municipal officers with field teams and monitor task completion.',
                },
              ].map((feature) => {
                const Icon = feature.icon

                return (
                  <div
                    key={feature.title}
                    className="rounded-2xl border border-slate-200 p-7 transition hover:-translate-y-1 hover:shadow-lg"
                  >
                    <div className="inline-flex rounded-xl bg-emerald-50 p-3 text-emerald-700">
                      <Icon size={25} />
                    </div>
                    <h3 className="mt-5 text-xl font-bold">
                      {feature.title}
                    </h3>
                    <p className="mt-3 leading-7 text-slate-600">
                      {feature.description}
                    </p>
                  </div>
                )
              })}
            </div>
          </div>
        </section>

        {/* Role Portals */}
        <section id="portals" className="py-20">
          <div className="mx-auto max-w-7xl px-6">
            <div className="text-center">
              <p className="font-semibold text-emerald-600">
                ACCESS YOUR PORTAL
              </p>
              <h2 className="mt-3 text-3xl font-bold md:text-4xl">
                One platform. Three experiences.
              </h2>
              <p className="mt-4 text-slate-600">
                Choose your role to continue.
              </p>
            </div>

            <div className="mt-12 grid gap-6 md:grid-cols-3">
              {roles.map((role) => {
                const Icon = role.icon

                return (
                  <div
                    key={role.title}
                    className="rounded-2xl border border-slate-200 bg-white p-7 shadow-sm transition hover:-translate-y-1 hover:shadow-xl"
                  >
                    <div className={`inline-flex rounded-xl p-3 ${role.color}`}>
                      <Icon size={28} />
                    </div>

                    <h3 className="mt-5 text-xl font-bold">{role.title}</h3>

                    <p className="mt-3 min-h-20 leading-7 text-slate-600">
                      {role.description}
                    </p>

                    <Link
                      to={role.path}
                      className="mt-6 inline-flex items-center gap-2 font-semibold text-emerald-700 hover:text-emerald-900"
                    >
                      Continue <ArrowRight size={18} />
                    </Link>
                  </div>
                )
              })}
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-8">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-3 px-6 text-sm text-slate-500 md:flex-row">
          <p>© 2026 SUVIDHA. Project prototype.</p>
          <p>Technology for smarter and more responsive cities.</p>
        </div>
      </footer>
    </div>
  )
}

export default LandingPage