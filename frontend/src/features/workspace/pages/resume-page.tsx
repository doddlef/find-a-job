import { useRef, useState } from 'react'
import type { ChangeEvent, DragEvent, FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { CardLoadingSkeleton } from '@/components/feedback/loading-panels'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'
import { ApiClientError } from '@/lib/api/types'
import {
  getWorkspace,
  selectResumeSource,
  uploadResumeFile,
  type ApplicationWorkspace,
  type ResumeSelectRequest,
} from '@/lib/api/workspace'

function renderError(error: unknown) {
  if (error instanceof ApiClientError) return `${error.code}: ${error.message}`
  if (error instanceof Error) return error.message
  return 'Unknown error'
}

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024
const ALLOWED_UPLOAD_EXTENSIONS = ['.pdf', '.docx']

export function ResumePage() {
  const queryClient = useQueryClient()
  const { applicationId } = useWorkspaceSession()
  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [isDragOver, setIsDragOver] = useState(false)
  const [extractedRawTextDraft, setExtractedRawTextDraft] = useState<string | null>(null)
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

  const uploadMutation = useMutation({
    mutationFn: ({ appId, file }: { appId: string; file: File }) => uploadResumeFile(appId, file),
    onSuccess: (data, variables) => {
      setValidationError(null)
      setSelectedFile(null)
      setExtractedRawTextDraft(data.resume?.raw_text ?? '')
      void queryClient.invalidateQueries({
        queryKey: ['workspace', variables.appId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', variables.appId],
      })
    },
  })

  const validateFile = (file: File): string | null => {
    const lower = file.name.toLowerCase()
    const allowed = ALLOWED_UPLOAD_EXTENSIONS.some((ext) => lower.endsWith(ext))
    if (!allowed) return 'Only PDF or DOCX files are supported.'
    if (file.size > MAX_UPLOAD_BYTES) return 'File exceeds 5MB client-side upload limit.'
    return null
  }

  const onFileSelected = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return
    const error = validateFile(file)
    if (error) {
      setValidationError(error)
      setSelectedFile(null)
      return
    }
    setValidationError(null)
    setSelectedFile(file)
  }

  const onDropFile = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setIsDragOver(false)
    const file = event.dataTransfer.files?.[0]
    if (!file) return
    const error = validateFile(file)
    if (error) {
      setValidationError(error)
      setSelectedFile(null)
      return
    }
    setValidationError(null)
    setSelectedFile(file)
  }

  const onUploadFile = () => {
    if (!applicationId) {
      setValidationError('Create or load a workspace first.')
      return
    }
    if (!selectedFile) {
      setValidationError('Choose a PDF or DOCX file first.')
      return
    }
    uploadMutation.mutate({ appId: applicationId, file: selectedFile })
  }

  const onSaveEditedExtractedText = () => {
    if (!applicationId) {
      setValidationError('Create or load a workspace first.')
      return
    }
    const rawText = (extractedRawTextDraft ?? workspaceQuery.data?.resume?.raw_text ?? '').trim()
    if (!rawText) {
      setValidationError('Extracted text cannot be empty when saving.')
      return
    }
    const fileName = workspaceQuery.data?.resume?.file_name ?? selectedFile?.name
    resumeSelectMutation.mutate({
      appId: applicationId,
      payload: {
        source: 'upload',
        raw_text: rawText,
        ...(fileName ? { file_name: fileName } : {}),
      },
    })
  }

  const onSubmitPreStored = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!applicationId) {
      setValidationError('Create or load a workspace first.')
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
          Upload PDF/DOCX or use a pre-stored resume for application{' '}
          <span className="font-mono">{applicationId}</span>.
        </p>

        <section className="space-y-4 rounded-lg border border-border p-4">
          <h2 className="text-sm font-semibold">Upload Resume File</h2>
          <div
            role="button"
            tabIndex={0}
            onDragOver={(event) => {
              event.preventDefault()
              setIsDragOver(true)
            }}
            onDragLeave={() => setIsDragOver(false)}
            onDrop={onDropFile}
            onClick={() => fileInputRef.current?.click()}
            onKeyDown={(event) => {
              if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault()
                fileInputRef.current?.click()
              }
            }}
            className={`cursor-pointer rounded-lg border border-dashed p-5 text-sm ${
              isDragOver
                ? 'border-foreground bg-muted/40'
                : 'border-border bg-muted/10 hover:bg-muted/30'
            }`}
          >
            <p className="font-medium">Drag & drop PDF/DOCX here, or click to choose</p>
            <p className="mt-1 text-xs text-muted-foreground">Max file size: 5MB</p>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              className="hidden"
              onChange={onFileSelected}
            />
          </div>
          <div className="flex flex-wrap gap-3">
            <Button type="button" onClick={onUploadFile} disabled={uploadMutation.isPending}>
              {uploadMutation.isPending ? 'Uploading...' : 'Upload resume file'}
            </Button>
            <Button asChild variant="outline">
              <Link to="/analysis">Next: Analysis Tabs</Link>
            </Button>
          </div>
          {selectedFile ? (
            <p className="text-xs text-muted-foreground">
              Selected file: {selectedFile.name} ({Math.ceil(selectedFile.size / 1024)} KB)
            </p>
          ) : null}
        </section>

        <section className="mt-4 space-y-3 rounded-lg border border-border p-4">
          <h2 className="text-sm font-semibold">Extracted Text Preview</h2>
          <textarea
            className="min-h-36 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            placeholder="Upload a resume file to preview extracted text..."
            value={extractedRawTextDraft ?? workspaceQuery.data?.resume?.raw_text ?? ''}
            onChange={(event) => setExtractedRawTextDraft(event.target.value)}
          />
          <div className="flex flex-wrap gap-3">
            <Button
              type="button"
              onClick={onSaveEditedExtractedText}
              disabled={
                resumeSelectMutation.isPending ||
                workspaceQuery.data?.resume?.source !== 'upload'
              }
            >
              {resumeSelectMutation.isPending ? 'Saving...' : 'Save edited extracted text'}
            </Button>
          </div>
        </section>

        <form className="mt-4 space-y-4 rounded-lg border border-border p-4" onSubmit={onSubmitPreStored}>
          <h2 className="text-sm font-semibold">Use Pre-stored Resume</h2>
          <label className="block max-w-md space-y-1">
            <span className="text-sm font-medium">Pre-stored resume ID</span>
            <input
              className="w-full rounded-md border border-input bg-background px-3 py-2 font-mono text-sm"
              value={preStoredResumeId}
              onChange={(event) => setPreStoredResumeId(event.target.value)}
              placeholder="resume_123"
            />
          </label>
          <Button type="submit" variant="outline" disabled={resumeSelectMutation.isPending}>
            Load pre-stored resume
          </Button>
        </form>

        {validationError ? <p className="mt-3 text-sm text-destructive">{validationError}</p> : null}
        {resumeSelectMutation.error ? (
          <p className="mt-3 text-sm text-destructive">{renderError(resumeSelectMutation.error)}</p>
        ) : null}
        {uploadMutation.error ? (
          <p className="mt-3 text-sm text-destructive">{renderError(uploadMutation.error)}</p>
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
            {workspaceQuery.data.resume.file_name ? (
              <p>
                <span className="text-muted-foreground">File:</span>{' '}
                {workspaceQuery.data.resume.file_name}
              </p>
            ) : null}
            {workspaceQuery.data.resume.file_size_bytes ? (
              <p>
                <span className="text-muted-foreground">File size:</span>{' '}
                {Math.ceil(workspaceQuery.data.resume.file_size_bytes / 1024)} KB
              </p>
            ) : null}
          </div>
        ) : null}
      </article>
    </main>
  )
}
