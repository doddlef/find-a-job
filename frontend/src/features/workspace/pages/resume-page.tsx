import { useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { CardLoadingSkeleton } from '@/components/feedback/loading-panels'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'
import { ApiClientError } from '@/lib/api/types'
import {
  getWorkspace,
  selectResumeSource,
  type ApplicationWorkspace,
  type ResumeSelectRequest,
  type ResumeSource,
} from '@/lib/api/workspace'

function renderError(error: unknown) {
  if (error instanceof ApiClientError) return `${error.code}: ${error.message}`
  if (error instanceof Error) return error.message
  return 'Unknown error'
}

export function ResumePage() {
  const queryClient = useQueryClient()
  const { applicationId } = useWorkspaceSession()
  const [resumeSource, setResumeSource] = useState<ResumeSource>('upload')
  const [uploadRawText, setUploadRawText] = useState('')
  const [uploadFileName, setUploadFileName] = useState('')
  const [preStoredResumeId, setPreStoredResumeId] = useState('')
  const [validationError, setValidationError] = useState<string | null>(null)

  const workspaceQuery = useQuery<ApplicationWorkspace>({
    queryKey: ['workspace', applicationId],
    queryFn: () => getWorkspace(applicationId!),
    enabled: Boolean(applicationId),
  })

  const resumeSelectMutation = useMutation({
    mutationFn: ({ appId, payload }: { appId: string; payload: ResumeSelectRequest }) =>
      selectResumeSource(appId, payload),
    onSuccess: (_, variables) => {
      setValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', variables.appId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', variables.appId],
      })
    },
  })

  const onSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!applicationId) {
      setValidationError('Create or load a workspace first.')
      return
    }

    if (resumeSource === 'upload') {
      const rawText = uploadRawText.trim()
      const fileName = uploadFileName.trim()
      if (!rawText && !fileName) {
        setValidationError('Upload source requires raw text or file name.')
        return
      }

      resumeSelectMutation.mutate({
        appId: applicationId,
        payload: {
          source: 'upload',
          ...(rawText ? { raw_text: rawText } : {}),
          ...(fileName ? { file_name: fileName } : {}),
        },
      })
      return
    }

    const resumeId = preStoredResumeId.trim()
    if (!resumeId) {
      setValidationError('Pre-stored source requires resume ID.')
      return
    }

    resumeSelectMutation.mutate({
      appId: applicationId,
      payload: { source: 'pre_stored', resume_id: resumeId },
    })
  }

  if (!applicationId) {
    return (
      <main className="mx-auto w-full max-w-4xl px-6 py-12">
        <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <p className="text-sm text-muted-foreground">
            No active workspace. Go to workspace step first.
          </p>
          <div className="mt-4">
            <Button asChild>
              <Link to="/workspace">Go to Workspace Step</Link>
            </Button>
          </div>
        </div>
      </main>
    )
  }

  return (
    <main className="mx-auto w-full max-w-4xl px-6 py-10">
      <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
        <h1 className="mb-2 text-2xl font-semibold tracking-tight">Upload Resume</h1>
        <p className="mb-5 text-sm text-muted-foreground">
          Select uploaded or pre-stored resume source for application{' '}
          <span className="font-mono">{applicationId}</span>.
        </p>

        <form className="space-y-4" onSubmit={onSubmit}>
          <div className="flex flex-wrap items-center gap-4">
            <label className="inline-flex items-center gap-2 text-sm">
              <input
                type="radio"
                name="resume-source"
                checked={resumeSource === 'upload'}
                onChange={() => setResumeSource('upload')}
              />
              Upload
            </label>
            <label className="inline-flex items-center gap-2 text-sm">
              <input
                type="radio"
                name="resume-source"
                checked={resumeSource === 'pre_stored'}
                onChange={() => setResumeSource('pre_stored')}
              />
              Pre-stored
            </label>
          </div>

          {resumeSource === 'upload' ? (
            <div className="grid gap-3 sm:grid-cols-2">
              <label className="block space-y-1 sm:col-span-2">
                <span className="text-sm font-medium">Raw resume text (optional if file name provided)</span>
                <textarea
                  className="min-h-28 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={uploadRawText}
                  onChange={(event) => setUploadRawText(event.target.value)}
                  placeholder="Paste resume text..."
                />
              </label>
              <label className="block space-y-1">
                <span className="text-sm font-medium">File name (optional if raw text provided)</span>
                <input
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={uploadFileName}
                  onChange={(event) => setUploadFileName(event.target.value)}
                  placeholder="resume.pdf"
                />
              </label>
            </div>
          ) : (
            <label className="block max-w-md space-y-1">
              <span className="text-sm font-medium">Pre-stored resume ID</span>
              <input
                className="w-full rounded-md border border-input bg-background px-3 py-2 font-mono text-sm"
                value={preStoredResumeId}
                onChange={(event) => setPreStoredResumeId(event.target.value)}
                placeholder="resume_123"
              />
            </label>
          )}

          <div className="flex flex-wrap gap-3">
            <Button type="submit" disabled={resumeSelectMutation.isPending}>
              {resumeSelectMutation.isPending ? 'Saving...' : 'Save resume source'}
            </Button>
            <Button asChild variant="outline">
              <Link to="/analysis">Next: Analysis Tabs</Link>
            </Button>
          </div>
        </form>

        {validationError ? <p className="mt-3 text-sm text-destructive">{validationError}</p> : null}
        {resumeSelectMutation.error ? (
          <p className="mt-3 text-sm text-destructive">{renderError(resumeSelectMutation.error)}</p>
        ) : null}
        {workspaceQuery.isLoading ? <CardLoadingSkeleton /> : null}
        {workspaceQuery.error ? (
          <p className="mt-3 text-sm text-destructive">{renderError(workspaceQuery.error)}</p>
        ) : null}

        {workspaceQuery.data?.resume ? (
          <div className="mt-4 rounded-lg border border-border bg-background p-3 text-sm">
            <p>
              <span className="text-muted-foreground">Selected source:</span>{' '}
              {workspaceQuery.data.resume.source}
            </p>
            <p>
              <span className="text-muted-foreground">Resume ID:</span>{' '}
              <span className="font-mono">{workspaceQuery.data.resume.resume_id}</span>
            </p>
          </div>
        ) : null}
      </article>
    </main>
  )
}
