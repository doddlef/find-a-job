import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'

export function IndexPage() {
  const { applicationId } = useWorkspaceSession()

  return (
    <main className="mx-auto w-full max-w-4xl px-6 py-12">
      <div className="rounded-xl border border-border bg-card p-8 shadow-sm">
        <h1 className="text-3xl font-semibold tracking-tight">Find A Job Copilot</h1>
        <p className="mt-3 text-sm text-muted-foreground">
          Run each step intentionally: create/load workspace, set resume source, and execute analysis
          actions from tabs.
        </p>

        <div className="mt-6 flex flex-wrap gap-3">
          <Button asChild>
            <Link to="/workspace">Start with Workspace</Link>
          </Button>
          {applicationId ? (
            <Button asChild variant="outline">
              <Link to="/analysis">Continue Current Workspace</Link>
            </Button>
          ) : null}
        </div>
      </div>
    </main>
  )
}
