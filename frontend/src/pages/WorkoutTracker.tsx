import { useState, useEffect } from 'react'
import { createWorkoutLog, listWorkoutLogs, deleteWorkoutLog } from '../api/workoutLogs'
import type { WorkoutLog } from '../api/workoutLogs'
import '../components/UI.css'
import './WorkoutTracker.css'

export default function WorkoutTracker() {
  const [logs, setLogs] = useState<WorkoutLog[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [exercise, setExercise] = useState('')
  const [weightKg, setWeightKg] = useState('')
  const [reps, setReps] = useState('')
  const [sets, setSets] = useState('1')
  const [notes, setNotes] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      const res = await listWorkoutLogs({ page, page_size: 20 })
      setLogs(res.items)
      setTotal(res.total)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [page])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!exercise.trim()) return
    setSubmitting(true)
    try {
      await createWorkoutLog({
        exercise: exercise.trim(),
        weight_kg: weightKg ? parseFloat(weightKg) : 0,
        reps: reps ? parseInt(reps, 10) : 0,
        sets: sets ? parseInt(sets, 10) : 1,
        notes: notes.trim() || undefined,
      })
      setExercise('')
      setWeightKg('')
      setReps('')
      setSets('1')
      setNotes('')
      load()
    } catch (err) {
      console.error(err)
    } finally {
      setSubmitting(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this log?')) return
    try {
      await deleteWorkoutLog(id)
      load()
    } catch (err) {
      console.error(err)
    }
  }

  const formatDate = (s: string) => new Date(s).toLocaleString()
  const totalPages = Math.ceil(total / 20) || 1

  return (
    <div className="page workout-tracker">
      <h1>Track Your Workout</h1>
      <p className="page-subtitle">Log your exercises with weight, reps, and sets to monitor progress.</p>

      <div className="card card-add-log">
        <h2>Add Workout Entry</h2>
        <form onSubmit={handleSubmit} className="workout-form">
          <div className="form-row">
            <div className="form-group flex-2">
              <label>Exercise</label>
              <input
                type="text"
                value={exercise}
                onChange={(e) => setExercise(e.target.value)}
                placeholder="e.g. Bench Press, Squat, Deadlift"
                required
              />
            </div>
            <div className="form-group">
              <label>Weight (kg)</label>
              <input
                type="number"
                value={weightKg}
                onChange={(e) => setWeightKg(e.target.value)}
                placeholder="0"
                min="0"
                step="0.5"
              />
            </div>
            <div className="form-group">
              <label>Reps</label>
              <input
                type="number"
                value={reps}
                onChange={(e) => setReps(e.target.value)}
                placeholder="0"
                min="0"
              />
            </div>
            <div className="form-group">
              <label>Sets</label>
              <input
                type="number"
                value={sets}
                onChange={(e) => setSets(e.target.value)}
                placeholder="1"
                min="1"
              />
            </div>
          </div>
          <div className="form-group">
            <label>Notes (optional)</label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="e.g. Felt strong, dropped weight on last set"
            />
          </div>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Adding...' : 'Add Entry'}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>Your Workout History</h2>
        {loading ? (
          <p>Loading...</p>
        ) : logs.length === 0 ? (
          <p className="empty-state">No workout entries yet. Add your first entry above!</p>
        ) : (
          <>
            <div className="log-list">
              {logs.map((log) => (
                <div key={log.id} className="log-item">
                  <div className="log-main">
                    <span className="log-exercise">{log.exercise}</span>
                    <span className="log-details">
                      {log.weight_kg > 0 && `${log.weight_kg} kg`}
                      {log.weight_kg > 0 && (log.reps > 0 || log.sets > 0) && ' · '}
                      {log.reps > 0 && `${log.reps} reps`}
                      {log.sets > 0 && ` × ${log.sets} sets`}
                    </span>
                  </div>
                  <div className="log-meta">
                    <span>{formatDate(log.created_at)}</span>
                    {log.notes && <span className="log-notes">{log.notes}</span>}
                  </div>
                  <button
                    className="btn btn-ghost btn-small"
                    onClick={() => handleDelete(log.id)}
                    aria-label="Delete"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
            <div className="pagination-bar">
              <span className="pagination-info">{total} entries</span>
              <div className="pagination-btns">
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
