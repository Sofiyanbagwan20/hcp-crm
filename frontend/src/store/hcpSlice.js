import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { endpoints } from '../api/client'

export const fetchHcps = createAsyncThunk('hcp/fetchHcps', async () => {
  const res = await endpoints.hcps()
  return res.data
})

const hcpSlice = createSlice({
  name: 'hcp',
  initialState: {
    list: [],
    status: 'idle',
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchHcps.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.list = action.payload
      })
      .addCase(fetchHcps.rejected, (state) => {
        state.status = 'failed'
      })
  },
})

export default hcpSlice.reducer
