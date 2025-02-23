import { createSlice } from '@reduxjs/toolkit'

// Define a type for the slice state
interface MigrationTableState {
  migrationsNeedsAccept: string[],
  migrationsViewStatus: string[]
}

// Define the initial state using that type
const initialState: MigrationTableState = {
  migrationsNeedsAccept: [],
  migrationsViewStatus: [],
}

export const tableSlice = createSlice({
  name: 'migration-table',
  // `createSlice` will infer the state type from the `initialState` argument
  initialState,
  reducers: {
    addMigrationNeedsAccept: (state, action) => {
      state.migrationsNeedsAccept.push(action.payload);
    },
    removeMigrationNeedsAccept: (state, action) =>{
      state.migrationsNeedsAccept.splice(state.migrationsNeedsAccept.indexOf(action.payload),1);
    },
    addMigrationViewStatus: (state, action) => {
      state.migrationsViewStatus.push(action.payload);
    },
    removeMigrationViewStatus: (state, action) =>{
      state.migrationsViewStatus.splice(state.migrationsViewStatus.indexOf(action.payload),1);
    }
  },
})

export const { addMigrationNeedsAccept, removeMigrationNeedsAccept, addMigrationViewStatus, removeMigrationViewStatus } = tableSlice.actions;
export default tableSlice.reducer;