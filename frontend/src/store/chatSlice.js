import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { endpoints } from '../api/client'

const sessionId =
  typeof window !== 'undefined' && window.crypto?.randomUUID
    ? window.crypto.randomUUID()
    : `session-${Date.now()}`

export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, repId }) => {
    const res = await endpoints.sendChatMessage({
      session_id: sessionId,
      message,
      rep_id: repId,
    })
    return res.data
  }
)

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    sessionId,
    messages: [
      {
        role: 'agent',
        text:
          "Hi, I'm your CRM assistant. Tell me about a visit, ask about an HCP, or say things like \"schedule a follow up next week\".",
      },
    ],
    pendingConfirmation: null, // holds tool_output when intent === log_interaction
    status: 'idle',
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', text: action.payload })
    },
    clearConfirmation: (state) => {
      state.pendingConfirmation = null
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.status = 'succeeded'
        const { reply, tool_used, data } = action.payload
        state.messages.push({ role: 'agent', text: reply, tool_used })
        if (tool_used === 'log_interaction' && data && !data.error) {
          state.pendingConfirmation = data
        }
      })
      .addCase(sendMessage.rejected, (state) => {
        state.status = 'failed'
        state.messages.push({
          role: 'agent',
          text: 'Something went wrong reaching the agent. Please try again.',
        })
      })
  },
})

export const { addUserMessage, clearConfirmation } = chatSlice.actions
export default chatSlice.reducer
