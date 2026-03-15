import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import { AppProviders } from '@/app/providers'
import { AppRouter } from '@/app/router'
import { AppErrorBoundary } from '@/components/feedback/app-error-boundary'
import { WorkspaceSessionProvider } from '@/features/workspace/workspace-session'

import './index.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <AppErrorBoundary>
      <AppProviders>
        <WorkspaceSessionProvider>
          <BrowserRouter>
            <AppRouter />
          </BrowserRouter>
        </WorkspaceSessionProvider>
      </AppProviders>
    </AppErrorBoundary>
  </StrictMode>,
)
