import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { checkIn, listAttendance, markAttendance } from '../api/attendance'
import { getAssignedMembers, listUsers } from '../api/users'
import type { Attendance } from '../api/attendance'
import type { User } from '../api/auth'
import '../components/UI.css'

export default function Attendance() {
  const { user } = useAuth()
  const [attendances, setAttendances] = useState<Attendance[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [members, setMembers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [checkingIn, setCheckingIn] = useState(false)
  const [markUserId, setMarkUserId] = useState<number | null>(null)
  const [markNotes, setMarkNotes] = useState('')
  const [filterUserId, setFilterUserId] = useState<number | ''>('')
  const [filterStart, setFilterStart] = useState('')
  const [filterEnd, setFilterEnd] = useState('')

  const canCheckIn = user?.role === 'member'
  const canMark = user?.role === 'trainer' || user?.role === 'admin'

  const load = async () => {
    setLoading(true)
    try {
      const params: Record<string, string | number | undefined> = {
        page,
        page_size: 20,
      }
      if (filterUserId) params.user_id = filterUserId
      if (filterStart) params.start_date = filterStart
      if (filterEnd) params.end_date = filterEnd
      const res = await listAttendance(params)
      setAttendances(res.items)
      setTotal(res.total)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    if (canMark) {
      if (user?.role === 'admin') {
        listUsers({ page_size: 500 }).then((r) => setMembers(r.items)).catch(() => setMembers([]))
      } else {
        getAssignedMembers().then(setMembers).catch(() => setMembers([]))
      }
    }
  }, [page, canMark, user?.role])

  const handleCheckIn = async () => {
    setCheckingIn(true)
    try {
      await checkIn()
      load()
    } catch (err) {
      console.error(err)
    } finally {
      setCheckingIn(false)
    }
  }

  const handleMarkAttendance = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!markUserId) return
    try {
      await markAttendance(markUserId, markNotes || undefined)
      setMarkUserId(null)
      setMarkNotes('')
      load()
    } catch (err) {
      console.error(err)
    }
  }

  const handleFilter = (e: React.FormEvent) => {
    e.preventDefault()
    setPage(1)
    load()
  }

  const formatDate = (s: string) => new Date(s).toLocaleString()

  const totalPages = Math.ceil(total / 20) || 1

  return (
    <div className="page">
      <h1>Attendance</h1>

      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        {canCheckIn && (
          <button
            className="btn btn-primary"
            onClick={handleCheckIn}
            disabled={checkingIn}
          >
            {checkingIn ? 'Checking in...' : 'Check In'}
          </button>
        )}
        {canMark && members.length > 0 && (
          <div className="card" style={{ flex: 1, minWidth: 300 }}>
            <h2>Mark Attendance</h2>
            <form onSubmit={handleMarkAttendance}>
              <div className="form-group">
                <label>Member</label>
                <select
                  value={markUserId ?? ''}
                  onChange={(e) => setMarkUserId(e.target.value ? Number(e.target.value) : null)}
                  required
                >
                  <option value="">Select member</option>
                  {members.map((m) => (
                    <option key={m.id} value={m.id}>{m.full_name} ({m.email})</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Notes (optional)</label>
                <input
                  type="text"
                  value={markNotes}
                  onChange={(e) => setMarkNotes(e.target.value)}
                  placeholder="Notes"
                />
              </div>
              <button type="submit" className="btn btn-primary">Mark</button>
            </form>
          </div>
        )}
      </div>

      <div className="card">
        <form onSubmit={handleFilter} style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
          {canMark && (
            <select
              value={filterUserId}
              onChange={(e) => setFilterUserId(e.target.value ? Number(e.target.value) : '')}
            >
              <option value="">All members</option>
              {members.map((m) => (
                <option key={m.id} value={m.id}>{m.full_name}</option>
              ))}
            </select>
          )}
          <input
            type="date"
            value={filterStart}
            onChange={(e) => setFilterStart(e.target.value)}
            placeholder="Start"
          />
          <input
            type="date"
            value={filterEnd}
            onChange={(e) => setFilterEnd(e.target.value)}
            placeholder="End"
          />
          <button type="submit" className="btn btn-secondary">Filter</button>
        </form>

        {loading ? (
          <p>Loading...</p>
        ) : (
          <>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>User ID</th>
                    <th>Check In</th>
                    <th>Check Out</th>
                    <th>Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {attendances.map((a) => (
                    <tr key={a.id}>
                      <td>{a.id}</td>
                      <td>{a.user_id}</td>
                      <td>{formatDate(a.check_in_time)}</td>
                      <td>{a.check_out_time ? formatDate(a.check_out_time) : '-'}</td>
                      <td>{a.notes || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
              <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{total} record(s)</span>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button
                  className="btn btn-secondary"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                >
                  Previous
                </button>
                <button
                  className="btn btn-secondary"
                  disabled={page >= totalPages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
