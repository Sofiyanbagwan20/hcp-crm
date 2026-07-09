import { useSelector, useDispatch } from 'react-redux'
import { loadDraftFromInteraction } from '../store/interactionsSlice'

export default function InteractionHistory() {
  const dispatch = useDispatch()
  const items = useSelector((s) => s.interactions.items)
  const hcps = useSelector((s) => s.hcp.list)

  const hcpName = (id) => hcps.find((h) => h.id === id)?.name || 'Unknown HCP'

  return (
    <div className="card">
      <p className="section-title">Recent Interactions</p>

      {items.length === 0 && (
        <p style={{ fontSize: 13.5, color: 'var(--ink-soft)' }}>
          Nothing logged yet — try either the chat or the form.
        </p>
      )}

      {items.slice(0, 8).map((item) => (
        <div className="history-item" key={item.id}>
          <div>
            <strong style={{ fontSize: 14 }}>{hcpName(item.hcp_id)}</strong>
            <div className="history-meta">
              {item.interaction_type} · {new Date(item.interaction_date).toLocaleDateString()} ·{' '}
              <span className={`pill ${item.sentiment}`}>{item.sentiment}</span>
            </div>
          </div>
          <button
            className="icon-btn"
            onClick={() => dispatch(loadDraftFromInteraction(item))}
          >
            Edit
          </button>
        </div>
      ))}
    </div>
  )
}
