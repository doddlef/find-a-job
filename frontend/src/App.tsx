import { Outlet, NavLink } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'

function App() {
  const { applicationId } = useWorkspaceSession()

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border">
        <div className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-3 px-6 py-4">
          <div>
            <p className="text-sm font-semibold tracking-wide">Find A Job</p>
            {applicationId ? (
              <p className="text-xs text-muted-foreground">
                Active workspace: <span className="font-mono">{applicationId}</span>
              </p>
            ) : (
              <p className="text-xs text-muted-foreground">No active workspace</p>
            )}
          </div>
          <nav className="flex flex-wrap gap-2">
            <Button asChild variant="ghost" size="sm">
              <NavLink to="/">1. Index</NavLink>
            </Button>
            <Button asChild variant="ghost" size="sm">
              <NavLink to="/workspace">2. Workspace</NavLink>
            </Button>
            <Button asChild variant="ghost" size="sm">
              <NavLink to="/resume">3. Upload Resume</NavLink>
            </Button>
            <Button asChild variant="ghost" size="sm">
              <NavLink to="/analysis">4. Analysis Tabs</NavLink>
            </Button>
          </nav>
        </div>
      </header>
      <Outlet />
    </div>
  )
}

export default App
