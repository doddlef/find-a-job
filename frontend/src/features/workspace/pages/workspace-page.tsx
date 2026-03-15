import { useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { Link, useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { CardLoadingSkeleton } from '@/components/feedback/loading-panels'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'
import { ApiClientError } from '@/lib/api/types'
import { createWorkspace, getWorkspace, type ApplicationWorkspace } from '@/lib/api/workspace'

function renderError(error: unknown) {
  if (error instanceof ApiClientError) return `${error.code}: ${error.message}`
  if (error instanceof Error) return error.message
  return 'Unknown error'
}

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

export function WorkspacePage() {
  const navigate = useNavigate()
  const { applicationId, setApplicationId } = useWorkspaceSession()
  const [targetRole, setTargetRole] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [workspaceIdInput, setWorkspaceIdInput] = useState(applicationId ?? '')

  const createMutation = useMutation({
    mutationFn: createWorkspace,
    onSuccess: (workspace) => {
      setApplicationId(workspace.application_id)
      navigate('/resume')
    },
  })

  const loadMutation = useMutation({
    mutationFn: (id: string) => getWorkspace(id),
    onSuccess: (workspace) => {
      setApplicationId(workspace.application_id)
      navigate('/resume')
    },
  })

  const workspaceQuery = useQuery<ApplicationWorkspace>({
    queryKey: ['workspace', applicationId],
    queryFn: () => getWorkspace(applicationId!),
    enabled: Boolean(applicationId),
  })

  const onCreate = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const role = targetRole.trim()
    const company = companyName.trim()
    if (!role || !company) return
    createMutation.mutate({ target_role: role, company_name: company })
  }

  const onLoad = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const id = workspaceIdInput.trim()
    if (!id) return
    loadMutation.mutate(id)
  }

  return (
    <main className="mx-auto grid w-full max-w-5xl gap-6 px-6 py-10 lg:grid-cols-2">
      <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
        <h1 className="mb-2 text-2xl font-semibold tracking-tight">Choose or Create Workspace</h1>
        <p className="mb-5 text-sm text-muted-foreground">
          This creates the application workspace ID used by all next steps.
        </p>

        <form className="space-y-3" onSubmit={onCreate}>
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
      </article>

      <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
        <h2 className="mb-2 text-xl font-semibold tracking-tight">Load Existing Workspace</h2>
        <p className="mb-5 text-sm text-muted-foreground">Paste an existing `application_id`.</p>

        <form className="space-y-3" onSubmit={onLoad}>
          <input
            className="w-full rounded-md border border-input bg-background px-3 py-2 font-mono text-sm"
            value={workspaceIdInput}
            onChange={(event) => setWorkspaceIdInput(event.target.value)}
            placeholder="application_id"
          />
          <Button type="submit" variant="outline" disabled={loadMutation.isPending}>
            {loadMutation.isPending ? 'Loading...' : 'Load workspace'}
          </Button>
        </form>

        {loadMutation.error ? (
          <p className="mt-3 text-sm text-destructive">{renderError(loadMutation.error)}</p>
        ) : null}
      </article>

      <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
        <h2 className="mb-2 text-xl font-semibold tracking-tight">Current Workspace</h2>
        {workspaceQuery.isLoading ? <CardLoadingSkeleton /> : null}
        {workspaceQuery.error ? (
          <p className="text-sm text-destructive">{renderError(workspaceQuery.error)}</p>
        ) : null}

        {workspaceQuery.data ? (
          <div className="space-y-3">
            <p className="text-sm">
              <span className="text-muted-foreground">Application ID:</span>{' '}
              <span className="font-mono">{workspaceQuery.data.application_id}</span>
            </p>
            <p className="text-sm">
              <span className="text-muted-foreground">Role:</span> {workspaceQuery.data.target_role}
            </p>
            <p className="text-sm">
              <span className="text-muted-foreground">Company:</span> {workspaceQuery.data.company_name}
            </p>
            <p className="text-sm">
              <span className="text-muted-foreground">Created:</span>{' '}
              {formatDate(workspaceQuery.data.created_at)}
            </p>
            <div className="pt-2">
              <Button asChild>
                <Link to="/resume">Next: Upload Resume</Link>
              </Button>
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">No active workspace selected yet.</p>
        )}
      </article>
    </main>
  )
}
