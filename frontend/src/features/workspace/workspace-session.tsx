/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useMemo, useState, type ReactNode } from 'react'

type WorkspaceSessionContextValue = {
  applicationId: string | null
  setApplicationId: (value: string | null) => void
}

const STORAGE_KEY = 'find-a-job.application-id'

const WorkspaceSessionContext = createContext<WorkspaceSessionContextValue | undefined>(undefined)

function readInitialApplicationId(): string | null {
  if (typeof window === 'undefined') return null
  return window.localStorage.getItem(STORAGE_KEY)
}

export function WorkspaceSessionProvider({ children }: { children: ReactNode }) {
  const [applicationId, setApplicationIdState] = useState<string | null>(readInitialApplicationId)

  const setApplicationId = (value: string | null) => {
    setApplicationIdState(value)
    if (typeof window === 'undefined') return
    if (value) {
      window.localStorage.setItem(STORAGE_KEY, value)
      return
    }
    window.localStorage.removeItem(STORAGE_KEY)
  }

  const contextValue = useMemo(
    () => ({
      applicationId,
      setApplicationId,
    }),
    [applicationId],
  )

  return (
    <WorkspaceSessionContext.Provider value={contextValue}>{children}</WorkspaceSessionContext.Provider>
  )
}

export function useWorkspaceSession() {
  const value = useContext(WorkspaceSessionContext)
  if (!value) {
    throw new Error('useWorkspaceSession must be used within WorkspaceSessionProvider')
  }
  return value
}
