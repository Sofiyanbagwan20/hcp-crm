import { useState, useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendMessage, addUserMessage, clearConfirmation } from '../store/chatSlice'
import { fetchInteractions } from '../store/interactionsSlice'
import ConfirmationCard from './ConfirmationCard.jsx'

export default function ChatMode() {
  const dispatch = useDispatch()
  const { messages, status, pendingConfirmation } = useSelector((s) => s.chat)
  const [input, setInput] = useState('')
  const logRef = useRef(null)

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, pendingConfirmation])

  const handleSend = () => {
    if (!input.trim()) return
    dispatch(addUserMessage(input))
    dispatch(sendMessage({ message: input, repId: null })).then(() => {
      dispatch(fetchInteractions())
    })
    setInput('')
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSend()
  }

  return (
    <div className="card chat-shell">
      <p className="section-title">Conversational Logging</p>

      <div className="chat-log" ref={logRef}>
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            {m.text}
          </div>
        ))}
        {pendingConfirmation && (
          <ConfirmationCard
            data={pendingConfirmation}
            onDismiss={() => dispatch(clearConfirmation())}
          />
        )}
        {status === 'loading' && <div className="bubble agent">Thinking…</div>}
      </div>

      <div className="chat-input-row">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder='Try: "Met Dr. Sharma today, discussed Cardivan, gave 2 samples, she wants trial data next week"'
        />
        <button className="btn btn-primary" onClick={handleSend}>
          Send
        </button>
      </div>
      <p className="chat-hint">
        Ask the assistant to log a visit, edit a past entry, look up an HCP, schedule a
        follow-up, or brief you before your next meeting.
      </p>
    </div>
  )
}
