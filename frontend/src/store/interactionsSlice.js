import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { endpoints } from '../api/client'

export const fetchInteractions = createAsyncThunk(
  'interactions/fetchAll',
  async (hcpId) => {
    const res = await endpoints.listInteractions(hcpId)
    return res.data
  }
)

export const submitInteraction = createAsyncThunk(
  'interactions/submit',
  async (payload) => {
    const res = await endpoints.createInteraction(payload)
    return res.data
  }
)

export const editInteraction = createAsyncThunk(
  'interactions/edit',
  async ({ id, payload }) => {
    const res = await endpoints.updateInteraction(id, payload)
    return res.data
  }
)

const initialFormState = {
  hcp_id: '',
  interaction_type: 'visit',
  products_discussed: [],
  key_points: '',
  sentiment: 'neutral',
  samples_given: 0,
  follow_up_action: '',
  source: 'form',
}

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState: {
    items: [],
    draft: { ...initialFormState },
    status: 'idle',
    editingId: null,
  },
  reducers: {
    updateDraftField: (state, action) => {
      const { field, value } = action.payload
      state.draft[field] = value
    },
    resetDraft: (state) => {
      state.draft = { ...initialFormState }
      state.editingId = null
    },
    loadDraftFromInteraction: (state, action) => {
      const interaction = action.payload
      state.draft = {
        hcp_id: interaction.hcp_id,
        interaction_type: interaction.interaction_type,
        products_discussed: interaction.products_discussed,
        key_points: interaction.key_points,
        sentiment: interaction.sentiment,
        samples_given: interaction.samples_given,
        follow_up_action: interaction.follow_up_action || '',
        source: interaction.source,
      }
      state.editingId = interaction.id
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.items = action.payload
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.items.unshift(action.payload)
        state.draft = { ...initialFormState }
      })
      .addCase(editInteraction.fulfilled, (state, action) => {
        const idx = state.items.findIndex((i) => i.id === action.payload.id)
        if (idx !== -1) state.items[idx] = action.payload
        state.editingId = null
      })
  },
})

export const { updateDraftField, resetDraft, loadDraftFromInteraction } =
  interactionsSlice.actions
export default interactionsSlice.reducer
