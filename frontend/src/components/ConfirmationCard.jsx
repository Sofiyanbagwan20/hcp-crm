export default function ConfirmationCard({ data, onDismiss }) {
  return (
    <div className="extraction-card">
      <div className="extraction-row">
        <span className="k">HCP</span>
        <span>{data.hcp_name}</span>
      </div>
      <div className="extraction-row">
        <span className="k">Type</span>
        <span>{data.interaction_type}</span>
      </div>
      <div className="extraction-row">
        <span className="k">Products</span>
        <span>{(data.products_discussed || []).join(', ') || '—'}</span>
      </div>
      <div className="extraction-row">
        <span className="k">Sentiment</span>
        <span className={`pill ${data.sentiment}`}>{data.sentiment}</span>
      </div>
      <div className="extraction-row">
        <span className="k">Samples Given</span>
        <span>{data.samples_given}</span>
      </div>
      <div className="extraction-row">
        <span className="k">Follow-up</span>
        <span>{data.follow_up_action || '—'}</span>
      </div>
      <div className="form-actions">
        <button className="btn btn-ghost" onClick={onDismiss}>
          Dismiss
        </button>
      </div>
    </div>
  )
}
