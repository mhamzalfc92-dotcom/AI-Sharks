import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { listWorkoutTips, createWorkoutTip } from '../api/workoutTips'
import type { WorkoutTip } from '../api/workoutTips'
import '../components/UI.css'

const CATEGORIES = ['strength', 'cardio', 'nutrition', 'recovery']

export default function WorkoutTips() {
  const { user } = useAuth()
  const [tips, setTips] = useState<WorkoutTip[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [category, setCategory] = useState('')
  const [loading, setLoading] = useState(true)
  const [showCreate, setShowCreate] = useState(false)
  const [createTitle, setCreateTitle] = useState('')
  const [createContent, setCreateContent] = useState('')
  const [createCategory, setCreateCategory] = useState('strength')
  const [createVisibility, setCreateVisibility] = useState('all')
  const [createError, setCreateError] = useState('')
  const [creating, setCreating] = useState(false)

  const canCreate = user?.role === 'trainer' || user?.role === 'admin'

  const load = async () => {
    setLoading(true)
    try {
      const res = await listWorkoutTips({
        page,
        page_size: 20,
        category: category || undefined,
      })
      setTips(res.items)
      setTotal(res.total)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [page, category])

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreateError('')
    setCreating(true)
    try {
      await createWorkoutTip({
        title: createTitle,
        content: createContent,
        category: createCategory,
        visibility: createVisibility,
      })
      setShowCreate(false)
      setCreateTitle('')
      setCreateContent('')
      setCreateCategory('strength')
      setCreateVisibility('all')
      load()
    } catch (err) {
      setCreateError(err instanceof Error ? err.message : 'Failed')
    } finally {
      setCreating(false)
    }
  }

  const formatDate = (s: string) => new Date(s).toLocaleDateString()

  const totalPages = Math.ceil(total / 20) || 1

  return (
    <div className="page">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h1>Workout Tips</h1>
        {canCreate && (
          <button onClick={() => setShowCreate(!showCreate)} className="btn btn-primary">
            {showCreate ? 'Cancel' : 'Create Tip'}
          </button>
        )}
      </div>

      {showCreate && canCreate && (
        <div className="card" style={{ marginBottom: '1rem' }}>
          <h2>Create Workout Tip</h2>
          <form onSubmit={handleCreate}>
            <div className="form-group">
              <label>Title</label>
              <input
                type="text"
                value={createTitle}
                onChange={(e) => setCreateTitle(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label>Content</label>
              <textarea
                value={createContent}
                onChange={(e) => setCreateContent(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label>Category</label>
              <select value={createCategory} onChange={(e) => setCreateCategory(e.target.value)}>
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Visibility</label>
              <select value={createVisibility} onChange={(e) => setCreateVisibility(e.target.value)}>
                <option value="all">All members</option>
                <option value="trainer_specific">Trainer-specific</option>
              </select>
            </div>
            {createError && <p className="error-msg">{createError}</p>}
            <button type="submit" className="btn btn-primary" disabled={creating}>
              {creating ? 'Creating...' : 'Create'}
            </button>
          </form>
        </div>
      )}

      <div className="card">
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
          <select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        {loading ? (
          <p>Loading...</p>
        ) : (
          <>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {tips.map((tip) => (
                <div key={tip.id} style={{ padding: '1rem', background: 'var(--bg)', borderRadius: 'var(--radius)', border: '1px solid var(--border)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                    <h3 style={{ margin: 0, fontSize: '1.1rem' }}>{tip.title}</h3>
                    <span className="badge badge-member">{tip.category}</span>
                  </div>
                  <p style={{ margin: 0, color: 'var(--text-muted)', whiteSpace: 'pre-wrap' }}>{tip.content}</p>
                  <p style={{ marginTop: '0.5rem', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                    {formatDate(tip.created_at)}
                  </p>
                </div>
              ))}
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
              <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>{total} tip(s)</span>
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
