import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { checkIn } from '../api/attendance'
import '../components/UI.css'
import './Dashboard.css'

export default function Dashboard() {
  const { user } = useAuth()
  const [checkingIn, setCheckingIn] = useState(false)
  const [checkInSuccess, setCheckInSuccess] = useState(false)

  const handleCheckIn = async () => {
    if (checkingIn) return
    setCheckingIn(true)
    setCheckInSuccess(false)
    try {
      await checkIn()
      setCheckInSuccess(true)
      setTimeout(() => setCheckInSuccess(false), 3000)
    } catch (err) {
      console.error(err)
    } finally {
      setCheckingIn(false)
    }
  }

  return (
    <div className="page dashboard-page">
      <header className="dashboard-header">
        <h1>Welcome back, {user?.full_name}</h1>
        <p className="dashboard-subtitle">
          You&apos;re logged in as <strong>{user?.role}</strong> — here&apos;s what you can do.
        </p>
      </header>

      <div className="dashboard-cards">
        {/* Member actions */}
        {user?.role === 'member' && (
          <>
            <div className="action-card action-card-checkin">
              <button
                className="action-card-inner"
                onClick={handleCheckIn}
                disabled={checkingIn}
                type="button"
              >
                <span className="action-icon" aria-hidden>✓</span>
                <span className="action-title">Check in to the gym</span>
                <span className="action-desc">
                  {checkInSuccess
                    ? 'You’re checked in!'
                    : checkingIn
                      ? 'Checking in...'
                      : 'Tap to record your arrival'}
                </span>
              </button>
            </div>

            <Link to="/attendance" className="action-card">
              <span className="action-icon" aria-hidden>📋</span>
              <span className="action-title">View attendance history</span>
              <span className="action-desc">See your past check-ins and visits</span>
              <span className="action-arrow">→</span>
            </Link>

            <Link to="/workout-tips" className="action-card">
              <span className="action-icon" aria-hidden>💡</span>
              <span className="action-title">Read workout tips</span>
              <span className="action-desc">Expert advice on strength, cardio, and recovery</span>
              <span className="action-arrow">→</span>
            </Link>

            <Link to="/workout-tracker" className="action-card">
              <span className="action-icon" aria-hidden>🏋️</span>
              <span className="action-title">Track your workout</span>
              <span className="action-desc">Log exercise, weight, reps, and sets</span>
              <span className="action-arrow">→</span>
            </Link>
          </>
        )}

        {/* Trainer actions */}
        {user?.role === 'trainer' && (
          <>
            <Link to="/attendance" className="action-card">
              <span className="action-icon" aria-hidden>✓</span>
              <span className="action-title">Mark member attendance</span>
              <span className="action-desc">Record check-ins for your assigned members</span>
              <span className="action-arrow">→</span>
            </Link>
            <Link to="/users" className="action-card">
              <span className="action-icon" aria-hidden>👥</span>
              <span className="action-title">View assigned members</span>
              <span className="action-desc">See members you&apos;re responsible for</span>
              <span className="action-arrow">→</span>
            </Link>
            <Link to="/workout-tips" className="action-card">
              <span className="action-icon" aria-hidden>💡</span>
              <span className="action-title">Post workout tips</span>
              <span className="action-desc">Share tips with members</span>
              <span className="action-arrow">→</span>
            </Link>
          </>
        )}

        {/* Admin actions */}
        {user?.role === 'admin' && (
          <>
            <Link to="/users" className="action-card">
              <span className="action-icon" aria-hidden>👥</span>
              <span className="action-title">Manage users</span>
              <span className="action-desc">View and manage all members and trainers</span>
              <span className="action-arrow">→</span>
            </Link>
            <Link to="/attendance" className="action-card">
              <span className="action-icon" aria-hidden>📊</span>
              <span className="action-title">View attendance reports</span>
              <span className="action-desc">See all gym attendance and reports</span>
              <span className="action-arrow">→</span>
            </Link>
            <Link to="/workout-tips" className="action-card">
              <span className="action-icon" aria-hidden>💡</span>
              <span className="action-title">Create workout tips</span>
              <span className="action-desc">Post tips for all members</span>
              <span className="action-arrow">→</span>
            </Link>
          </>
        )}
      </div>
    </div>
  )
}
