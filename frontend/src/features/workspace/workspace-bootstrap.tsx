import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { Button } from '@/components/ui/button'
import { ApiClientError } from '@/lib/api/types'
import {
  analyzeJobDescription,
  createWorkspace,
  exportPolishedResumePdf,
  fetchCompanyIntel,
  generateColdMessage,
  generateCoverLetter,
  generateInterviewPrep,
  type GeneratedArtifact,
  getWorkflowState,
  getWorkspace,
  type ApplicationWorkspace,
  type CompanyIntel,
  type InterviewPrepPackage,
  type JobDescriptionAnalysis,
  type ResumeExportPdfResult,
  type ResumePolishResult,
  type ResumeSource,
  type ResumeSelectRequest,
  type WorkflowStepState,
  polishResume,
  selectResumeSource,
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

function parseInterviewPrepPayload(content: string): InterviewPrepPackage | null {
  try {
    const parsed = JSON.parse(content) as Partial<InterviewPrepPackage>
    if (
      !Array.isArray(parsed.classic_questions) ||
      !Array.isArray(parsed.role_specific_questions) ||
      !Array.isArray(parsed.star_story_prompts) ||
      !Array.isArray(parsed.questions_for_interviewer) ||
      !Array.isArray(parsed.prep_notes)
    ) {
      return null
    }

    return {
      classic_questions: parsed.classic_questions,
      role_specific_questions: parsed.role_specific_questions,
      star_story_prompts: parsed.star_story_prompts,
      questions_for_interviewer: parsed.questions_for_interviewer,
      prep_notes: parsed.prep_notes,
    }
  } catch {
    return null
  }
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

function JobDescriptionAnalysisPanel({ analysis }: { analysis: JobDescriptionAnalysis }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-lg border border-border bg-background p-3">
          <p className="text-xs text-muted-foreground">Salary</p>
          <p className="mt-1 text-sm">{analysis.salary ?? 'Not provided'}</p>
        </div>
        <div className="rounded-lg border border-border bg-background p-3">
          <p className="text-xs text-muted-foreground">Location</p>
          <p className="mt-1 text-sm">{analysis.location ?? 'Not provided'}</p>
        </div>
        <div className="rounded-lg border border-border bg-background p-3">
          <p className="text-xs text-muted-foreground">Suggestion rate</p>
          <p className="mt-1 text-sm font-semibold">{analysis.suggestion_rate}/100</p>
        </div>
      </div>

      <div className="rounded-lg border border-border bg-background p-3">
        <p className="text-xs text-muted-foreground">Suggestion reason</p>
        <p className="mt-1 text-sm">{analysis.suggestion_reason}</p>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-lg border border-border bg-background p-3">
          <p className="mb-2 text-xs text-muted-foreground">Requirements with priority</p>
          <ul className="space-y-2">
            {analysis.requirements.length === 0 ? (
              <li className="text-sm text-muted-foreground">No requirements extracted.</li>
            ) : (
              analysis.requirements.map((item) => (
                <li key={`${item.text}-${item.priority}`} className="text-sm">
                  <span>{item.text}</span>{' '}
                  <span className="rounded bg-muted px-1.5 py-0.5 text-xs">{item.priority}</span>
                </li>
              ))
            )}
          </ul>
        </div>
        <div className="rounded-lg border border-border bg-background p-3">
          <p className="mb-2 text-xs text-muted-foreground">Keywords</p>
          <div className="flex flex-wrap gap-2">
            {analysis.keywords.length === 0 ? (
              <span className="text-sm text-muted-foreground">No keywords extracted.</span>
            ) : (
              analysis.keywords.map((item) => (
                <span key={item} className="rounded bg-muted px-2 py-1 text-xs">
                  {item}
                </span>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export function WorkspaceBootstrap() {
  const queryClient = useQueryClient()
  const [targetRole, setTargetRole] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [workspaceIdInput, setWorkspaceIdInput] = useState('')
  const [selectedApplicationId, setSelectedApplicationId] = useState<string | null>(null)
  const [resumeSource, setResumeSource] = useState<ResumeSource>('upload')
  const [uploadRawText, setUploadRawText] = useState('')
  const [uploadFileName, setUploadFileName] = useState('')
  const [preStoredResumeId, setPreStoredResumeId] = useState('')
  const [resumeValidationError, setResumeValidationError] = useState<string | null>(null)
  const [jdText, setJdText] = useState('')
  const [jdValidationError, setJdValidationError] = useState<string | null>(null)
  const [resumePolishValidationError, setResumePolishValidationError] = useState<string | null>(null)
  const [companyIntelValidationError, setCompanyIntelValidationError] = useState<string | null>(null)
  const [communicationValidationError, setCommunicationValidationError] = useState<string | null>(null)
  const [interviewPrepValidationError, setInterviewPrepValidationError] = useState<string | null>(null)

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

  const resumeSelectMutation = useMutation({
    mutationFn: ({ applicationId, payload }: { applicationId: string; payload: ResumeSelectRequest }) =>
      selectResumeSource(applicationId, payload),
    onSuccess: (_, variables) => {
      setResumeValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', variables.applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', variables.applicationId],
      })
    },
  })

  const jdAnalysisMutation = useMutation({
    mutationFn: ({ applicationId, jdTextInput }: { applicationId: string; jdTextInput: string }) =>
      analyzeJobDescription(applicationId, { jd_text: jdTextInput }),
    onSuccess: (_, variables) => {
      setJdValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', variables.applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', variables.applicationId],
      })
    },
  })

  const resumePolishMutation = useMutation({
    mutationFn: (applicationId: string) => polishResume(applicationId),
    onSuccess: (_, applicationId) => {
      setResumePolishValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', applicationId],
      })
    },
  })

  const resumePdfMutation = useMutation({
    mutationFn: (applicationId: string) => exportPolishedResumePdf(applicationId),
  })

  const companyIntelMutation = useMutation({
    mutationFn: (applicationId: string) => fetchCompanyIntel(applicationId),
    onSuccess: (_, applicationId) => {
      setCompanyIntelValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', applicationId],
      })
    },
  })

  const coverLetterMutation = useMutation({
    mutationFn: (applicationId: string) => generateCoverLetter(applicationId),
    onSuccess: (_, applicationId) => {
      setCommunicationValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', applicationId],
      })
    },
  })

  const coldMessageMutation = useMutation({
    mutationFn: (applicationId: string) => generateColdMessage(applicationId),
    onSuccess: (_, applicationId) => {
      setCommunicationValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', applicationId],
      })
    },
  })

  const interviewPrepMutation = useMutation({
    mutationFn: (applicationId: string) => generateInterviewPrep(applicationId),
    onSuccess: (_, applicationId) => {
      setInterviewPrepValidationError(null)
      void queryClient.invalidateQueries({
        queryKey: ['workspace', applicationId],
      })
      void queryClient.invalidateQueries({
        queryKey: ['workspace-workflow', applicationId],
      })
    },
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

  const onSelectResume = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!selectedApplicationId) {
      setResumeValidationError('Load or create a workspace first.')
      return
    }

    if (resumeSource === 'upload') {
      const rawText = uploadRawText.trim()
      const fileName = uploadFileName.trim()
      if (!rawText && !fileName) {
        setResumeValidationError('Upload source requires raw text or file name.')
        return
      }

      resumeSelectMutation.mutate({
        applicationId: selectedApplicationId,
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
      setResumeValidationError('Pre-stored source requires resume ID.')
      return
    }

    resumeSelectMutation.mutate({
      applicationId: selectedApplicationId,
      payload: {
        source: 'pre_stored',
        resume_id: resumeId,
      },
    })
  }

  const onAnalyzeJobDescription = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!selectedApplicationId) {
      setJdValidationError('Load or create a workspace first.')
      return
    }

    const input = jdText.trim()
    if (!input) {
      setJdValidationError('Job description text is required.')
      return
    }

    jdAnalysisMutation.mutate({
      applicationId: selectedApplicationId,
      jdTextInput: input,
    })
  }

  const onPolishResume = () => {
    if (!selectedApplicationId) {
      setResumePolishValidationError('Load or create a workspace first.')
      return
    }

    resumePolishMutation.mutate(selectedApplicationId)
  }

  const onExportPdf = () => {
    if (!selectedApplicationId) {
      setResumePolishValidationError('Load or create a workspace first.')
      return
    }

    resumePdfMutation.mutate(selectedApplicationId)
  }

  const onFetchCompanyIntel = () => {
    if (!selectedApplicationId) {
      setCompanyIntelValidationError('Load or create a workspace first.')
      return
    }

    companyIntelMutation.mutate(selectedApplicationId)
  }

  const onGenerateCoverLetter = () => {
    if (!selectedApplicationId) {
      setCommunicationValidationError('Load or create a workspace first.')
      return
    }

    coverLetterMutation.mutate(selectedApplicationId)
  }

  const onGenerateColdMessage = () => {
    if (!selectedApplicationId) {
      setCommunicationValidationError('Load or create a workspace first.')
      return
    }

    coldMessageMutation.mutate(selectedApplicationId)
  }

  const onGenerateInterviewPrep = () => {
    if (!selectedApplicationId) {
      setInterviewPrepValidationError('Load or create a workspace first.')
      return
    }

    interviewPrepMutation.mutate(selectedApplicationId)
  }

  const effectiveAnalysis =
    jdAnalysisMutation.data?.analysis ?? workspaceQuery.data?.job_description_analysis ?? null
  const effectivePolishResult: ResumePolishResult | null =
    resumePolishMutation.data ?? workspaceQuery.data?.resume_polish_result ?? null
  const exportedPdf: ResumeExportPdfResult | null = resumePdfMutation.data ?? null
  const effectiveCompanyIntel: CompanyIntel | null =
    companyIntelMutation.data?.intel ?? workspaceQuery.data?.company_intel ?? null
  const effectiveCoverLetter: GeneratedArtifact | null =
    coverLetterMutation.data ??
    workspaceQuery.data?.artifacts?.find((item) => item.artifact_type === 'cover_letter') ??
    null
  const effectiveColdMessage: GeneratedArtifact | null =
    coldMessageMutation.data ??
    workspaceQuery.data?.artifacts?.find((item) => item.artifact_type === 'cold_message') ??
    null
  const effectiveInterviewPrepArtifact: GeneratedArtifact | null =
    interviewPrepMutation.data?.artifact ??
    workspaceQuery.data?.artifacts?.find((item) => item.artifact_type === 'interview_prep') ??
    null
  const effectiveInterviewPrep: InterviewPrepPackage | null =
    interviewPrepMutation.data?.interview_prep ??
    (effectiveInterviewPrepArtifact
      ? parseInterviewPrepPayload(effectiveInterviewPrepArtifact.content)
      : null)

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

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Resume Source Selection</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Select uploaded or pre-stored resume for the active workspace.
          </p>

          <form className="space-y-4" onSubmit={onSelectResume}>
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
                    placeholder="Paste resume text here..."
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
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm font-mono"
                  value={preStoredResumeId}
                  onChange={(event) => setPreStoredResumeId(event.target.value)}
                  placeholder="resume_123"
                />
              </label>
            )}

            <Button type="submit" disabled={resumeSelectMutation.isPending}>
              {resumeSelectMutation.isPending ? 'Saving...' : 'Select resume source'}
            </Button>
          </form>

          {resumeValidationError ? (
            <p className="mt-3 text-sm text-destructive">{resumeValidationError}</p>
          ) : null}

          {resumeSelectMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(resumeSelectMutation.error)}</p>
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

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Job Description Analysis</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Analyze pasted job description and get structured key points.
          </p>

          <form className="space-y-4" onSubmit={onAnalyzeJobDescription}>
            <label className="block space-y-1">
              <span className="text-sm font-medium">Job description text</span>
              <textarea
                className="min-h-36 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                value={jdText}
                onChange={(event) => setJdText(event.target.value)}
                placeholder="Paste full JD text here..."
              />
            </label>
            <Button type="submit" disabled={jdAnalysisMutation.isPending}>
              {jdAnalysisMutation.isPending ? 'Analyzing...' : 'Analyze JD'}
            </Button>
          </form>

          {jdValidationError ? <p className="mt-3 text-sm text-destructive">{jdValidationError}</p> : null}
          {jdAnalysisMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(jdAnalysisMutation.error)}</p>
          ) : null}

          <div className="mt-4">
            {effectiveAnalysis ? (
              <JobDescriptionAnalysisPanel analysis={effectiveAnalysis} />
            ) : (
              <p className="text-sm text-muted-foreground">No analysis yet. Submit JD text to start.</p>
            )}
          </div>
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Resume Polish and PDF Export</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Trigger resume polish explicitly, then optionally export the polished output as PDF.
          </p>

          <div className="mb-4 flex flex-wrap gap-3">
            <Button onClick={onPolishResume} disabled={resumePolishMutation.isPending}>
              {resumePolishMutation.isPending ? 'Polishing...' : 'Polish resume'}
            </Button>
            <Button onClick={onExportPdf} variant="outline" disabled={resumePdfMutation.isPending}>
              {resumePdfMutation.isPending ? 'Exporting...' : 'Export PDF'}
            </Button>
          </div>

          {resumePolishValidationError ? (
            <p className="mt-3 text-sm text-destructive">{resumePolishValidationError}</p>
          ) : null}
          {resumePolishMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(resumePolishMutation.error)}</p>
          ) : null}
          {resumePdfMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(resumePdfMutation.error)}</p>
          ) : null}

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-lg border border-border bg-background p-3">
              <p className="mb-2 text-xs text-muted-foreground">Profile gaps</p>
              {effectivePolishResult?.profile_gaps?.length ? (
                <ul className="list-disc space-y-1 pl-5 text-sm">
                  {effectivePolishResult.profile_gaps.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground">No polish output yet.</p>
              )}
            </div>
            <div className="rounded-lg border border-border bg-background p-3">
              <p className="mb-2 text-xs text-muted-foreground">Improvement points</p>
              {effectivePolishResult?.improvement_points?.length ? (
                <ul className="list-disc space-y-1 pl-5 text-sm">
                  {effectivePolishResult.improvement_points.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground">No polish output yet.</p>
              )}
            </div>
          </div>

          {exportedPdf ? (
            <div className="mt-4 rounded-lg border border-border bg-background p-3 text-sm">
              <p>
                <span className="text-muted-foreground">File:</span> {exportedPdf.file_name}
              </p>
              <p>
                <span className="text-muted-foreground">Mime:</span> {exportedPdf.mime_type}
              </p>
              <a
                className="mt-2 inline-block text-sm underline"
                download={exportedPdf.file_name}
                href={`data:${exportedPdf.mime_type};base64,${exportedPdf.content_base64}`}
              >
                Download exported PDF
              </a>
            </div>
          ) : null}
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Company Signals</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Trigger company intelligence fetch and review source-backed updates.
          </p>

          <Button onClick={onFetchCompanyIntel} disabled={companyIntelMutation.isPending}>
            {companyIntelMutation.isPending ? 'Fetching company signals...' : 'Fetch company signals'}
          </Button>

          {companyIntelValidationError ? (
            <p className="mt-3 text-sm text-destructive">{companyIntelValidationError}</p>
          ) : null}
          {companyIntelMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(companyIntelMutation.error)}</p>
          ) : null}

          {effectiveCompanyIntel ? (
            <div className="mt-4 space-y-3">
              <div className="rounded-lg border border-border bg-background p-3 text-sm">
                <p>
                  <span className="text-muted-foreground">Company:</span> {effectiveCompanyIntel.company_name}
                </p>
                <p>
                  <span className="text-muted-foreground">Relevance:</span>{' '}
                  {effectiveCompanyIntel.relevance_note}
                </p>
              </div>
              <div className="space-y-3">
                {effectiveCompanyIntel.signals.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No signals returned.</p>
                ) : (
                  effectiveCompanyIntel.signals.map((signal) => (
                    <div
                      key={`${signal.source_url}-${signal.published_at}`}
                      className="rounded-lg border border-border bg-background p-3 text-sm"
                    >
                      <p className="font-medium">{signal.title}</p>
                      <p className="mt-1 text-muted-foreground">{signal.summary}</p>
                      <p className="mt-2 text-xs text-muted-foreground">
                        Published: {formatDate(signal.published_at)}
                      </p>
                      <a
                        className="mt-1 inline-block text-xs underline"
                        href={signal.source_url}
                        rel="noreferrer"
                        target="_blank"
                      >
                        Source link
                      </a>
                    </div>
                  ))
                )}
              </div>
            </div>
          ) : (
            <p className="mt-3 text-sm text-muted-foreground">
              No company signals yet. Trigger the fetch action to load results.
            </p>
          )}
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Communication Assets</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Generate cover letter and cold message only when explicitly requested.
          </p>

          <div className="mb-4 flex flex-wrap gap-3">
            <Button onClick={onGenerateCoverLetter} disabled={coverLetterMutation.isPending}>
              {coverLetterMutation.isPending ? 'Generating cover letter...' : 'Generate cover letter'}
            </Button>
            <Button
              onClick={onGenerateColdMessage}
              disabled={coldMessageMutation.isPending}
              variant="outline"
            >
              {coldMessageMutation.isPending ? 'Generating cold message...' : 'Generate cold message'}
            </Button>
          </div>

          {communicationValidationError ? (
            <p className="mt-3 text-sm text-destructive">{communicationValidationError}</p>
          ) : null}
          {coverLetterMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(coverLetterMutation.error)}</p>
          ) : null}
          {coldMessageMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(coldMessageMutation.error)}</p>
          ) : null}

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-lg border border-border bg-background p-3">
              <p className="mb-2 text-xs text-muted-foreground">Cover letter artifact</p>
              {effectiveCoverLetter ? (
                <div className="space-y-2 text-sm">
                  <p>
                    <span className="text-muted-foreground">Version:</span> {effectiveCoverLetter.version}
                  </p>
                  <p>
                    <span className="text-muted-foreground">Created:</span>{' '}
                    {formatDate(effectiveCoverLetter.created_at)}
                  </p>
                  <p className="whitespace-pre-wrap rounded border border-border p-2 text-sm">
                    {effectiveCoverLetter.content}
                  </p>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No cover letter generated yet.</p>
              )}
            </div>

            <div className="rounded-lg border border-border bg-background p-3">
              <p className="mb-2 text-xs text-muted-foreground">Cold message artifact</p>
              {effectiveColdMessage ? (
                <div className="space-y-2 text-sm">
                  <p>
                    <span className="text-muted-foreground">Version:</span> {effectiveColdMessage.version}
                  </p>
                  <p>
                    <span className="text-muted-foreground">Created:</span>{' '}
                    {formatDate(effectiveColdMessage.created_at)}
                  </p>
                  <p className="whitespace-pre-wrap rounded border border-border p-2 text-sm">
                    {effectiveColdMessage.content}
                  </p>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No cold message generated yet.</p>
              )}
            </div>
          </div>
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <h2 className="mb-2 text-xl font-semibold tracking-tight">Interview Prep Package</h2>
          <p className="mb-5 text-sm text-muted-foreground">
            Generate the interview prep package explicitly with classic and role-specific questions.
          </p>

          <div className="mb-4">
            <Button onClick={onGenerateInterviewPrep} disabled={interviewPrepMutation.isPending}>
              {interviewPrepMutation.isPending
                ? 'Generating interview prep...'
                : 'Generate interview prep package'}
            </Button>
          </div>

          {interviewPrepValidationError ? (
            <p className="mt-3 text-sm text-destructive">{interviewPrepValidationError}</p>
          ) : null}
          {interviewPrepMutation.error ? (
            <p className="mt-3 text-sm text-destructive">{renderError(interviewPrepMutation.error)}</p>
          ) : null}

          {effectiveInterviewPrepArtifact ? (
            <div className="mb-3 rounded-lg border border-border bg-background p-3 text-sm">
              <p>
                <span className="text-muted-foreground">Artifact version:</span>{' '}
                {effectiveInterviewPrepArtifact.version}
              </p>
              <p>
                <span className="text-muted-foreground">Created:</span>{' '}
                {formatDate(effectiveInterviewPrepArtifact.created_at)}
              </p>
            </div>
          ) : null}

          {effectiveInterviewPrep ? (
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg border border-border bg-background p-3">
                <p className="mb-2 text-xs text-muted-foreground">Classic questions</p>
                {effectiveInterviewPrep.classic_questions.length ? (
                  <ul className="list-disc space-y-1 pl-5 text-sm">
                    {effectiveInterviewPrep.classic_questions.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No classic questions returned.</p>
                )}
              </div>

              <div className="rounded-lg border border-border bg-background p-3">
                <p className="mb-2 text-xs text-muted-foreground">Role-specific questions</p>
                {effectiveInterviewPrep.role_specific_questions.length ? (
                  <ul className="list-disc space-y-1 pl-5 text-sm">
                    {effectiveInterviewPrep.role_specific_questions.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No role-specific questions returned.</p>
                )}
              </div>

              <div className="rounded-lg border border-border bg-background p-3">
                <p className="mb-2 text-xs text-muted-foreground">STAR story prompts</p>
                {effectiveInterviewPrep.star_story_prompts.length ? (
                  <ul className="list-disc space-y-1 pl-5 text-sm">
                    {effectiveInterviewPrep.star_story_prompts.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No STAR prompts returned.</p>
                )}
              </div>

              <div className="rounded-lg border border-border bg-background p-3">
                <p className="mb-2 text-xs text-muted-foreground">Questions for interviewer</p>
                {effectiveInterviewPrep.questions_for_interviewer.length ? (
                  <ul className="list-disc space-y-1 pl-5 text-sm">
                    {effectiveInterviewPrep.questions_for_interviewer.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No interviewer questions returned.</p>
                )}
              </div>

              <div className="rounded-lg border border-border bg-background p-3 sm:col-span-2">
                <p className="mb-2 text-xs text-muted-foreground">Prep notes</p>
                {effectiveInterviewPrep.prep_notes.length ? (
                  <ul className="list-disc space-y-1 pl-5 text-sm">
                    {effectiveInterviewPrep.prep_notes.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground">No prep notes returned.</p>
                )}
              </div>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">
              No interview prep package yet. Trigger generation to load results.
            </p>
          )}
        </article>
      </section>
    </main>
  )
}
