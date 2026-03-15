import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import { AppProviders } from '@/app/providers'
import { AppRouter } from '@/app/router'
import { WorkspaceSessionProvider } from '@/features/workspace/workspace-session'

import './index.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <AppProviders>
      <WorkspaceSessionProvider>
        <BrowserRouter>
          <AppRouter />
        </BrowserRouter>
      </WorkspaceSessionProvider>
    </AppProviders>
  </StrictMode>,
)
