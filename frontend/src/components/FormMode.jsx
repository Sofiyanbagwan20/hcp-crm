import { useSelector, useDispatch } from 'react-redux'
import {
  updateDraftField,
  submitInteraction,
  editInteraction,
  resetDraft,
} from '../store/interactionsSlice'

const PRODUCT_OPTIONS = ['Cardivan', 'GlucoBalance', 'OncoRest', 'NeuroCalm', 'ImmunoBoost']
const SENTIMENTS = ['positive', 'neutral', 'negative']
const TYPES = ['visit', 'call', 'email', 'conference']

export default function FormMode() {
  const dispatch = useDispatch()
  const { draft, editingId } = useSelector((s) => s.interactions)
  const hcps = useSelector((s) => s.hcp.list)

  const setField = (field, value) => dispatch(updateDraftField({ field, value }))

  const toggleProduct = (p) => {
    const current = draft.products_discussed || []
    const next = current.includes(p)
      ? current.filter((x) => x !== p)
      : [...current, p]
    setField('products_discussed', next)
  }

  const handleSubmit = () => {
    if (!draft.hcp_id) return
    if (editingId) {
      dispatch(editInteraction({ id: editingId, payload: draft }))
    } else {
      dispatch(submitInteraction(draft))
    }
  }

  return (
    <div className="card">
      <p className="section-title">
        {editingId ? 'Edit Interaction' : 'Log a New Interaction'}
      </p>

      <div className="form-grid">
        <div className="field">
          <label>Healthcare Professional</label>
          <select
            value={draft.hcp_id}
            onChange={(e) => setField('hcp_id', e.target.value)}
          >
            <option value="">Select HCP…</option>
            {hcps.map((h) => (
              <option key={h.id} value={h.id}>
                {h.name} {h.specialty ? `— ${h.specialty}` : ''}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label>Interaction Type</label>
          <select
            value={draft.interaction_type}
            onChange={(e) => setField('interaction_type', e.target.value)}
          >
            {TYPES.map((t) => (
              <option key={t} value={t}>
                {t[0].toUpperCase() + t.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="field full">
          <label>Products Discussed</label>
          <div className="chip-row">
            {PRODUCT_OPTIONS.map((p) => (
              <button
                key={p}
                type="button"
                className={`chip ${draft.products_discussed?.includes(p) ? 'selected' : ''}`}
                onClick={() => toggleProduct(p)}
              >
                {p}
              </button>
            ))}
          </div>
        </div>

        <div className="field full">
          <label>Key Discussion Points</label>
          <textarea
            value={draft.key_points}
            onChange={(e) => setField('key_points', e.target.value)}
            placeholder="What was discussed, questions raised, objections, etc."
          />
        </div>

        <div className="field">
          <label>Sentiment</label>
          <select
            value={draft.sentiment}
            onChange={(e) => setField('sentiment', e.target.value)}
          >
            {SENTIMENTS.map((s) => (
              <option key={s} value={s}>
                {s[0].toUpperCase() + s.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label>Samples Given</label>
          <input
            type="number"
            min="0"
            value={draft.samples_given}
            onChange={(e) => setField('samples_given', Number(e.target.value))}
          />
        </div>

        <div className="field full">
          <label>Follow-up Action</label>
          <input
            type="text"
            value={draft.follow_up_action}
            onChange={(e) => setField('follow_up_action', e.target.value)}
            placeholder="e.g. Send clinical trial data next week"
          />
        </div>
      </div>

      <div className="form-actions">
        <button className="btn btn-ghost" onClick={() => dispatch(resetDraft())}>
          Clear
        </button>
        <button className="btn btn-primary" onClick={handleSubmit}>
          {editingId ? 'Save Changes' : 'Log Interaction'}
        </button>
      </div>
    </div>
  )
}
