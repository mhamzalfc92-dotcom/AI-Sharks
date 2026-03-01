import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { logout } from '../api/auth'
import './Layout.css'

export default function Layout() {
  const { user, setUser } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    setUser(null)
    navigate('/login')
  }

  const nav = [
    { path: '/', label: 'Dashboard' },
    ...(user?.role === 'admin' ? [{ path: '/users', label: 'Users' }] : []),
    { path: '/attendance', label: 'Attendance' },
    { path: '/workout-tips', label: 'Workout Tips' },
    { path: '/workout-tracker', label: 'Track Workout' },
  ]

  return (
    <div className="layout">
      <header className="header">
        <Link to="/" className="logo">Gym</Link>
        <nav className="nav">
          {nav.map((n) => (
            <Link
              key={n.path}
              to={n.path}
              className={location.pathname === n.path ? 'active' : ''}
            >
              {n.label}
            </Link>
          ))}
        </nav>
        <div className="user">
          <span className="role">{user?.role}</span>
          <span className="email">{user?.email}</span>
          <button onClick={handleLogout} className="btn btn-ghost">Logout</button>
        </div>
      </header>
      <main className="main">
        <Outlet />
      </main>
    </div>
  )
}
