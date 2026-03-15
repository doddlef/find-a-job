import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'

import { Button } from '@/components/ui/button'
import { ApiClientError } from '@/lib/api/types'
import {
  createWorkspace,
  getWorkflowState,
  getWorkspace,
  type ApplicationWorkspace,
  type WorkflowStepState,
} from '@/lib/api/workspace'

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

function renderError(error: unknown) {
  if (error instanceof ApiClientError) {
    return `${error.code}: ${error.message}`
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Unknown error'
}

function WorkflowStateTable({ workflowState }: { workflowState: WorkflowStepState[] }) {
  if (workflowState.length === 0) {
    return <p className="text-sm text-muted-foreground">No workflow state yet.</p>
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="w-full text-left text-sm">
        <thead className="bg-muted/40 text-muted-foreground">
          <tr>
            <th className="px-3 py-2 font-medium">Step</th>
            <th className="px-3 py-2 font-medium">Progress</th>
            <th className="px-3 py-2 font-medium">Updated</th>
          </tr>
        </thead>
        <tbody>
          {workflowState.map((item) => (
            <tr key={item.step} className="border-t border-border">
              <td className="px-3 py-2 font-mono text-xs sm:text-sm">{item.step}</td>
              <td className="px-3 py-2">{item.progress}</td>
              <td className="px-3 py-2 text-muted-foreground">{formatDate(item.updated_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function WorkspaceBootstrap() {
  const [targetRole, setTargetRole] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [workspaceIdInput, setWorkspaceIdInput] = useState('')
  const [selectedApplicationId, setSelectedApplicationId] = useState<string | null>(null)

  const createMutation = useMutation({
    mutationFn: createWorkspace,
    onSuccess: (workspace) => {
      setSelectedApplicationId(workspace.application_id)
      setWorkspaceIdInput(workspace.application_id)
    },
  })

  const workspaceQuery = useQuery<ApplicationWorkspace>({
    queryKey: ['workspace', selectedApplicationId],
    queryFn: () => getWorkspace(selectedApplicationId!),
    enabled: Boolean(selectedApplicationId),
  })

  const workflowQuery = useQuery({
    queryKey: ['workspace-workflow', selectedApplicationId],
    queryFn: () => getWorkflowState(selectedApplicationId!),
    enabled: Boolean(selectedApplicationId),
  })

  const effectiveWorkflow = useMemo(() => {
    if (workflowQuery.data?.workflow_state) {
      return workflowQuery.data.workflow_state
    }

    if (workspaceQuery.data?.workflow_state) {
      return workspaceQuery.data.workflow_state
    }

    return []
  }, [workflowQuery.data?.workflow_state, workspaceQuery.data?.workflow_state])

  const onCreateWorkspace = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const nextRole = targetRole.trim()
    const nextCompany = companyName.trim()
    if (!nextRole || !nextCompany) {
      return
    }

    createMutation.mutate({
      target_role: nextRole,
      company_name: nextCompany,
    })
  }

  const onLoadWorkspace = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const nextId = workspaceIdInput.trim()
    if (!nextId) {
      return
    }

    setSelectedApplicationId(nextId)
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl items-start px-6 py-12">
      <section className="grid w-full gap-6 lg:grid-cols-2">
        <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <h1 className="mb-2 text-2xl font-semibold tracking-tight">Workspace Bootstrap</h1>
          <p className="mb-5 text-sm text-muted-foreground">
            Create a workspace or load an existing one by application ID.
          </p>

          <form className="space-y-3" onSubmit={onCreateWorkspace}>
            <label className="block space-y-1">
              <span className="text-sm font-medium">Target role</span>
              <input
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                value={targetRole}
                onChange={(event) => setTargetRole(event.target.value)}
                placeholder="e.g. Backend Engineer"
              />
            </label>

            <label className="block space-y-1">
              <span className="text-sm font-medium">Company name</span>
              <input
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                value={companyName}
                onChange={(event) => setCompanyName(event.target.value)}
                placeholder="e.g. Stripe"
              />
            </label>

            <Button type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Creating...' : 'Create workspace'}
            </Button>
          </form>

          {createMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(createMutation.error)}</p>
          ) : null}

          {selectedApplicationId ? (
            <p className="mt-3 text-sm text-muted-foreground">
              Active application ID: <span className="font-mono">{selectedApplicationId}</span>
            </p>
          ) : null}
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Load Existing Workspace</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Fetch workspace snapshot and workflow state.
          </p>

          <form className="mb-5 flex flex-col gap-3 sm:flex-row" onSubmit={onLoadWorkspace}>
            <input
              className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm font-mono"
              value={workspaceIdInput}
              onChange={(event) => setWorkspaceIdInput(event.target.value)}
              placeholder="application_id"
            />
            <Button type="submit" variant="outline">
              Load workspace
            </Button>
          </form>

          {workspaceQuery.isLoading ? <p className="text-sm">Loading workspace...</p> : null}
          {workspaceQuery.error ? (
            <p className="text-sm text-destructive">{renderError(workspaceQuery.error)}</p>
          ) : null}

          {workspaceQuery.data ? (
            <div className="space-y-4">
              <div className="rounded-lg border border-border bg-background p-3">
                <p className="text-sm">
                  <span className="text-muted-foreground">Role:</span>{' '}
                  {workspaceQuery.data.target_role}
                </p>
                <p className="text-sm">
                  <span className="text-muted-foreground">Company:</span>{' '}
                  {workspaceQuery.data.company_name}
                </p>
                <p className="text-sm">
                  <span className="text-muted-foreground">Created:</span>{' '}
                  {formatDate(workspaceQuery.data.created_at)}
                </p>
              </div>

              {workflowQuery.isLoading ? <p className="text-sm">Loading workflow state...</p> : null}
              {workflowQuery.error ? (
                <p className="text-sm text-destructive">{renderError(workflowQuery.error)}</p>
              ) : null}
              <WorkflowStateTable workflowState={effectiveWorkflow} />
            </div>
          ) : null}
        </article>
      </section>
    </main>
  )
}
