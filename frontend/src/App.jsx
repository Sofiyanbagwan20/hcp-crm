import { useEffect, useState } from 'react'
import { useDispatch } from 'react-redux'
import { fetchHcps } from './store/hcpSlice'
import { fetchInteractions } from './store/interactionsSlice'
import FormMode from './components/FormMode.jsx'
import ChatMode from './components/ChatMode.jsx'
import InteractionHistory from './components/InteractionHistory.jsx'

export default function App() {
  const dispatch = useDispatch()
  const [mode, setMode] = useState('chat') // 'chat' | 'form'

  useEffect(() => {
    dispatch(fetchHcps())
    dispatch(fetchInteractions())
  }, [dispatch])

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">HCP Module · Log Interaction</p>
          <h1>Field Interaction Log</h1>
        </div>
        <span className="rep-tag">Rep: Aditi Kulkarni · Pune West</span>
      </header>

      <div className="mode-toggle">
        <button
          className={mode === 'chat' ? 'active' : ''}
          onClick={() => setMode('chat')}
        >
          Chat with Assistant
        </button>
        <button
          className={mode === 'form' ? 'active' : ''}
          onClick={() => setMode('form')}
        >
          Structured Form
        </button>
      </div>

      <div className="two-col">
        <div>{mode === 'chat' ? <ChatMode /> : <FormMode />}</div>
        <InteractionHistory />
      </div>
    </div>
  )
}
