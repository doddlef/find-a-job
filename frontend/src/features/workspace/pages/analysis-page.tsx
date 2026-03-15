import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/button'
import { useWorkspaceSession } from '@/features/workspace/workspace-session'
import { ApiClientError } from '@/lib/api/types'
import {
  analyzeJobDescription,
  exportPolishedResumePdf,
  fetchCompanyIntel,
  generateColdMessage,
  generateCoverLetter,
  generateInterviewPrep,
  getWorkflowState,
  getWorkspace,
  polishResume,
  type ApplicationWorkspace,
  type CompanyIntel,
  type GeneratedArtifact,
  type InterviewPrepPackage,
  type JobDescriptionAnalysis,
  type ResumeExportPdfResult,
  type ResumePolishResult,
} from '@/lib/api/workspace'

type AnalysisTab = 'jd' | 'polish' | 'company' | 'communication' | 'interview'
type StepVisualState = 'pending' | 'in_progress' | 'done' | 'blocked'

function formatDate(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

function renderError(error: unknown) {
  if (error instanceof ApiClientError) return `${error.code}: ${error.message}`
  if (error instanceof Error) return error.message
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

function latestArtifact(artifacts: GeneratedArtifact[], type: GeneratedArtifact['artifact_type']) {
  const items = artifacts.filter((item) => item.artifact_type === type)
  if (!items.length) return null
  return items.reduce((current, next) => (next.version > current.version ? next : current))
}

function GateNotice({ message }: { message: string | null }) {
  if (!message) return null
  return <p className="text-sm text-muted-foreground">{message}</p>
}

function StepStateBadge({ state }: { state: StepVisualState }) {
  const styles: Record<StepVisualState, { label: string; icon: string; className: string }> = {
    pending: {
      label: 'Pending',
      icon: '○',
      className: 'bg-muted text-muted-foreground',
    },
    in_progress: {
      label: 'In Progress',
      icon: '◔',
      className: 'bg-amber-100 text-amber-700',
    },
    done: {
      label: 'Done',
      icon: '✓',
      className: 'bg-emerald-100 text-emerald-700',
    },
    blocked: {
      label: 'Blocked',
      icon: '!',
      className: 'bg-rose-100 text-rose-700',
    },
  }
  const style = styles[state]
  return (
    <span
      className={`inline-flex items-center gap-1 rounded px-2 py-0.5 text-[11px] font-medium ${style.className}`}
    >
      <span>{style.icon}</span>
      <span>{style.label}</span>
    </span>
  )
}

export function AnalysisPage() {
  const queryClient = useQueryClient()
  const { applicationId } = useWorkspaceSession()
  const [activeTab, setActiveTab] = useState<AnalysisTab>('jd')
  const [jdText, setJdText] = useState('')
  const [jdValidationError, setJdValidationError] = useState<string | null>(null)
  const [resumePolishValidationError, setResumePolishValidationError] = useState<string | null>(null)
  const [companyIntelValidationError, setCompanyIntelValidationError] = useState<string | null>(null)
  const [communicationValidationError, setCommunicationValidationError] = useState<string | null>(null)
  const [interviewPrepValidationError, setInterviewPrepValidationError] = useState<string | null>(null)

  const workspaceQuery = useQuery<ApplicationWorkspace>({
    queryKey: ['workspace', applicationId],
    queryFn: () => getWorkspace(applicationId!),
    enabled: Boolean(applicationId),
  })

  const workflowQuery = useQuery({
    queryKey: ['workspace-workflow', applicationId],
    queryFn: () => getWorkflowState(applicationId!),
    enabled: Boolean(applicationId),
  })

  const jdAnalysisMutation = useMutation({
    mutationFn: ({ appId, text }: { appId: string; text: string }) =>
      analyzeJobDescription(appId, { jd_text: text }),
    onSuccess: (_, variables) => {
      setJdValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', variables.appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', variables.appId] })
    },
  })

  const resumePolishMutation = useMutation({
    mutationFn: (appId: string) => polishResume(appId),
    onSuccess: (_, appId) => {
      setResumePolishValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', appId] })
    },
  })

  const resumePdfMutation = useMutation({
    mutationFn: (appId: string) => exportPolishedResumePdf(appId),
  })

  const companyIntelMutation = useMutation({
    mutationFn: (appId: string) => fetchCompanyIntel(appId),
    onSuccess: (_, appId) => {
      setCompanyIntelValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', appId] })
    },
  })

  const coverLetterMutation = useMutation({
    mutationFn: (appId: string) => generateCoverLetter(appId),
    onSuccess: (_, appId) => {
      setCommunicationValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', appId] })
    },
  })

  const coldMessageMutation = useMutation({
    mutationFn: (appId: string) => generateColdMessage(appId),
    onSuccess: (_, appId) => {
      setCommunicationValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', appId] })
    },
  })

  const interviewPrepMutation = useMutation({
    mutationFn: (appId: string) => generateInterviewPrep(appId),
    onSuccess: (_, appId) => {
      setInterviewPrepValidationError(null)
      void queryClient.invalidateQueries({ queryKey: ['workspace', appId] })
      void queryClient.invalidateQueries({ queryKey: ['workspace-workflow', appId] })
    },
  })

  const effectiveWorkflow = useMemo(() => {
    if (workflowQuery.data?.workflow_state) return workflowQuery.data.workflow_state
    if (workspaceQuery.data?.workflow_state) return workspaceQuery.data.workflow_state
    return []
  }, [workflowQuery.data?.workflow_state, workspaceQuery.data?.workflow_state])

  const doneSteps = useMemo(() => {
    return new Set(
      effectiveWorkflow.filter((item) => item.progress === 'done').map((item) => item.step),
    )
  }, [effectiveWorkflow])

  const canAnalyzeJd = doneSteps.has('resume_selected')
  const canPolish = doneSteps.has('jd_analyzed')
  const canExportPdf = doneSteps.has('resume_polished')
  const canFetchCompanyIntel = doneSteps.has('resume_polished')
  const canGenerateCommunication = doneSteps.has('company_intel_fetched')
  const canGenerateInterviewPrep = doneSteps.has('communication_generated')

  const jdGateMessage = canAnalyzeJd
    ? null
    : 'JD analysis is locked until resume selection is completed.'
  const polishGateMessage = canPolish
    ? null
    : 'Resume polish is locked until JD analysis is completed.'
  const companyGateMessage = canFetchCompanyIntel
    ? null
    : 'Company signals are locked until resume polish is completed.'
  const communicationGateMessage = canGenerateCommunication
    ? null
    : 'Communication assets are locked until company signals are fetched.'
  const interviewGateMessage = canGenerateInterviewPrep
    ? null
    : 'Interview prep is locked until communication assets are generated.'

  const jdTabState: StepVisualState = jdAnalysisMutation.isPending
    ? 'in_progress'
    : doneSteps.has('jd_analyzed')
      ? 'done'
      : canAnalyzeJd
        ? 'pending'
        : 'blocked'
  const polishTabState: StepVisualState =
    resumePolishMutation.isPending || resumePdfMutation.isPending
      ? 'in_progress'
      : doneSteps.has('resume_polished')
        ? 'done'
        : canPolish
          ? 'pending'
          : 'blocked'
  const companyTabState: StepVisualState = companyIntelMutation.isPending
    ? 'in_progress'
    : doneSteps.has('company_intel_fetched')
      ? 'done'
      : canFetchCompanyIntel
        ? 'pending'
        : 'blocked'
  const communicationTabState: StepVisualState =
    coverLetterMutation.isPending || coldMessageMutation.isPending
      ? 'in_progress'
      : doneSteps.has('communication_generated')
        ? 'done'
        : canGenerateCommunication
          ? 'pending'
          : 'blocked'
  const interviewTabState: StepVisualState = interviewPrepMutation.isPending
    ? 'in_progress'
    : doneSteps.has('interview_prep_generated')
      ? 'done'
      : canGenerateInterviewPrep
        ? 'pending'
        : 'blocked'

  const tabItems: Array<{ id: AnalysisTab; label: string; state: StepVisualState }> = [
    { id: 'jd', label: 'JD Analysis', state: jdTabState },
    { id: 'polish', label: 'Resume Polish', state: polishTabState },
    { id: 'company', label: 'Company Signals', state: companyTabState },
    { id: 'communication', label: 'Communication Assets', state: communicationTabState },
    { id: 'interview', label: 'Interview Prep', state: interviewTabState },
  ]

  const trackedSteps = [
    'resume_selected',
    'jd_analyzed',
    'resume_polished',
    'company_intel_fetched',
    'communication_generated',
    'interview_prep_generated',
  ]
  const doneCount = trackedSteps.filter((step) => doneSteps.has(step)).length
  const progressPercent = Math.round((doneCount / trackedSteps.length) * 100)

  const effectiveAnalysis: JobDescriptionAnalysis | null =
    jdAnalysisMutation.data?.analysis ?? workspaceQuery.data?.job_description_analysis ?? null
  const effectivePolish: ResumePolishResult | null =
    resumePolishMutation.data ?? workspaceQuery.data?.resume_polish_result ?? null
  const exportedPdf: ResumeExportPdfResult | null = resumePdfMutation.data ?? null
  const effectiveCompanyIntel: CompanyIntel | null =
    companyIntelMutation.data?.intel ?? workspaceQuery.data?.company_intel ?? null

  const workspaceArtifacts = workspaceQuery.data?.artifacts ?? []
  const effectiveCoverLetter: GeneratedArtifact | null =
    coverLetterMutation.data ?? latestArtifact(workspaceArtifacts, 'cover_letter')
  const effectiveColdMessage: GeneratedArtifact | null =
    coldMessageMutation.data ?? latestArtifact(workspaceArtifacts, 'cold_message')
  const effectiveInterviewArtifact: GeneratedArtifact | null =
    interviewPrepMutation.data?.artifact ?? latestArtifact(workspaceArtifacts, 'interview_prep')
  const effectiveInterviewPrep: InterviewPrepPackage | null =
    interviewPrepMutation.data?.interview_prep ??
    (effectiveInterviewArtifact ? parseInterviewPrepPayload(effectiveInterviewArtifact.content) : null)

  const withWorkspace = (onValid: (appId: string) => void, onMissing: (message: string) => void) => {
    if (!applicationId) {
      onMissing('Create or load a workspace first.')
      return
    }
    onValid(applicationId)
  }

  const onAnalyzeJd = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const input = jdText.trim()
    if (!input) {
      setJdValidationError('Job description text is required.')
      return
    }
    withWorkspace(
      (appId) => jdAnalysisMutation.mutate({ appId, text: input }),
      (message) => setJdValidationError(message),
    )
  }

  const onPolishResume = () =>
    withWorkspace(
      (appId) => resumePolishMutation.mutate(appId),
      (message) => setResumePolishValidationError(message),
    )

  const onExportPdf = () =>
    withWorkspace(
      (appId) => resumePdfMutation.mutate(appId),
      (message) => setResumePolishValidationError(message),
    )

  const onFetchCompanyIntel = () =>
    withWorkspace(
      (appId) => companyIntelMutation.mutate(appId),
      (message) => setCompanyIntelValidationError(message),
    )

  const onGenerateCoverLetter = () =>
    withWorkspace(
      (appId) => coverLetterMutation.mutate(appId),
      (message) => setCommunicationValidationError(message),
    )

  const onGenerateColdMessage = () =>
    withWorkspace(
      (appId) => coldMessageMutation.mutate(appId),
      (message) => setCommunicationValidationError(message),
    )

  const onGenerateInterviewPrep = () =>
    withWorkspace(
      (appId) => interviewPrepMutation.mutate(appId),
      (message) => setInterviewPrepValidationError(message),
    )

  if (!applicationId) {
    return (
      <main className="mx-auto w-full max-w-4xl px-6 py-12">
        <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <p className="text-sm text-muted-foreground">
            No active workspace. Start from workspace step first.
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
    <main className="mx-auto w-full max-w-6xl px-6 py-10">
      <section className="space-y-6">
        <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <h1 className="text-2xl font-semibold tracking-tight">Analysis Workspace</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Application ID: <span className="font-mono">{applicationId}</span>
          </p>
          {workspaceQuery.data ? (
            <p className="mt-1 text-sm text-muted-foreground">
              {workspaceQuery.data.target_role} at {workspaceQuery.data.company_name}
            </p>
          ) : null}
        </article>

        <article className="rounded-xl border border-border bg-card p-6 shadow-sm">
          <h2 className="mb-4 text-xl font-semibold tracking-tight">Analysis Tabs</h2>
          <div className="mb-4 rounded-lg border border-border bg-background p-3">
            <div className="mb-2 flex items-center justify-between text-xs">
              <span className="text-muted-foreground">Workflow progress</span>
              <span className="font-medium">{doneCount}/6 completed</span>
            </div>
            <div className="h-2 overflow-hidden rounded bg-muted">
              <div
                className="h-full rounded bg-foreground/80 transition-all"
                style={{ width: `${progressPercent}%` }}
              />
            </div>
            {workflowQuery.isLoading ? (
              <p className="mt-2 text-xs text-muted-foreground">Refreshing workflow state...</p>
            ) : null}
            {workflowQuery.error ? (
              <p className="mt-2 text-xs text-destructive">{renderError(workflowQuery.error)}</p>
            ) : null}
          </div>
          <div className="mb-5 flex flex-wrap gap-2">
            {tabItems.map((tab) => (
              <Button
                key={tab.id}
                variant={activeTab === tab.id ? 'default' : 'outline'}
                onClick={() => setActiveTab(tab.id)}
                className="h-auto py-2"
              >
                <span className="flex items-center gap-2">
                  <span>{tab.label}</span>
                  <StepStateBadge state={tab.state} />
                </span>
              </Button>
            ))}
          </div>

          {activeTab === 'jd' ? (
            <div className="space-y-4">
              <form className="space-y-3" onSubmit={onAnalyzeJd}>
                <label className="block space-y-1">
                  <span className="text-sm font-medium">Job description text</span>
                  <textarea
                    className="min-h-36 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                    value={jdText}
                    onChange={(event) => setJdText(event.target.value)}
                    placeholder="Paste full JD text..."
                  />
                </label>
                <Button type="submit" disabled={jdAnalysisMutation.isPending || !canAnalyzeJd}>
                  {jdAnalysisMutation.isPending ? 'Analyzing...' : 'Analyze JD'}
                </Button>
              </form>
              <GateNotice message={jdGateMessage} />
              {jdValidationError ? <p className="text-sm text-destructive">{jdValidationError}</p> : null}
              {jdAnalysisMutation.error ? (
                <p className="text-sm text-destructive">{renderError(jdAnalysisMutation.error)}</p>
              ) : null}
              {effectiveAnalysis ? (
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="rounded-lg border border-border bg-background p-3">
                    <p className="text-xs text-muted-foreground">Salary</p>
                    <p className="mt-1 text-sm">{effectiveAnalysis.salary ?? 'Not provided'}</p>
                    <p className="mt-2 text-xs text-muted-foreground">Location</p>
                    <p className="mt-1 text-sm">{effectiveAnalysis.location ?? 'Not provided'}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background p-3">
                    <p className="text-xs text-muted-foreground">Suggestion rate</p>
                    <p className="mt-1 text-sm font-semibold">{effectiveAnalysis.suggestion_rate}/100</p>
                    <p className="mt-2 text-xs text-muted-foreground">Reason</p>
                    <p className="mt-1 text-sm">{effectiveAnalysis.suggestion_reason}</p>
                  </div>
                  <div className="rounded-lg border border-border bg-background p-3">
                    <p className="mb-2 text-xs text-muted-foreground">Requirements with priority</p>
                    {effectiveAnalysis.requirements.length ? (
                      <ul className="space-y-1 text-sm">
                        {effectiveAnalysis.requirements.map((item) => (
                          <li key={`${item.text}-${item.priority}`}>
                            {item.text}{' '}
                            <span className="rounded bg-muted px-1.5 py-0.5 text-xs">{item.priority}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-sm text-muted-foreground">No requirements extracted.</p>
                    )}
                  </div>
                  <div className="rounded-lg border border-border bg-background p-3">
                    <p className="mb-2 text-xs text-muted-foreground">Keywords</p>
                    {effectiveAnalysis.keywords.length ? (
                      <div className="flex flex-wrap gap-2">
                        {effectiveAnalysis.keywords.map((keyword) => (
                          <span key={keyword} className="rounded bg-muted px-2 py-1 text-xs">
                            {keyword}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <p className="text-sm text-muted-foreground">No keywords extracted.</p>
                    )}
                  </div>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No JD analysis yet.</p>
              )}
            </div>
          ) : null}

          {activeTab === 'polish' ? (
            <div className="space-y-4">
              <div className="flex flex-wrap gap-3">
                <Button onClick={onPolishResume} disabled={resumePolishMutation.isPending || !canPolish}>
                  {resumePolishMutation.isPending ? 'Polishing...' : 'Polish Resume'}
                </Button>
                <Button
                  onClick={onExportPdf}
                  variant="outline"
                  disabled={resumePdfMutation.isPending || !canExportPdf}
                >
                  {resumePdfMutation.isPending ? 'Exporting...' : 'Export PDF'}
                </Button>
              </div>
              <GateNotice message={polishGateMessage} />
              {!canExportPdf ? (
                <p className="text-sm text-muted-foreground">
                  PDF export is locked until resume polish is completed.
                </p>
              ) : null}
              {resumePolishValidationError ? (
                <p className="text-sm text-destructive">{resumePolishValidationError}</p>
              ) : null}
              {resumePolishMutation.error ? (
                <p className="text-sm text-destructive">{renderError(resumePolishMutation.error)}</p>
              ) : null}
              {resumePdfMutation.error ? (
                <p className="text-sm text-destructive">{renderError(resumePdfMutation.error)}</p>
              ) : null}
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-lg border border-border bg-background p-3">
                  <p className="mb-2 text-xs text-muted-foreground">Profile gaps</p>
                  {effectivePolish?.profile_gaps.length ? (
                    <ul className="list-disc space-y-1 pl-5 text-sm">
                      {effectivePolish.profile_gaps.map((item) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-muted-foreground">No polish output yet.</p>
                  )}
                </div>
                <div className="rounded-lg border border-border bg-background p-3">
                  <p className="mb-2 text-xs text-muted-foreground">Improvement points</p>
                  {effectivePolish?.improvement_points.length ? (
                    <ul className="list-disc space-y-1 pl-5 text-sm">
                      {effectivePolish.improvement_points.map((item) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-muted-foreground">No polish output yet.</p>
                  )}
                </div>
              </div>
              {exportedPdf ? (
                <div className="rounded-lg border border-border bg-background p-3 text-sm">
                  <p>
                    <span className="text-muted-foreground">File:</span> {exportedPdf.file_name}
                  </p>
                  <a
                    className="mt-2 inline-block underline"
                    download={exportedPdf.file_name}
                    href={`data:${exportedPdf.mime_type};base64,${exportedPdf.content_base64}`}
                  >
                    Download exported PDF
                  </a>
                </div>
              ) : null}
            </div>
          ) : null}

          {activeTab === 'company' ? (
            <div className="space-y-4">
              <Button
                onClick={onFetchCompanyIntel}
                disabled={companyIntelMutation.isPending || !canFetchCompanyIntel}
              >
                {companyIntelMutation.isPending ? 'Fetching...' : 'Fetch Company Signals'}
              </Button>
              <GateNotice message={companyGateMessage} />
              {companyIntelValidationError ? (
                <p className="text-sm text-destructive">{companyIntelValidationError}</p>
              ) : null}
              {companyIntelMutation.error ? (
                <p className="text-sm text-destructive">{renderError(companyIntelMutation.error)}</p>
              ) : null}
              {effectiveCompanyIntel ? (
                <div className="space-y-3">
                  <div className="rounded-lg border border-border bg-background p-3 text-sm">
                    <p>
                      <span className="text-muted-foreground">Company:</span>{' '}
                      {effectiveCompanyIntel.company_name}
                    </p>
                    <p>
                      <span className="text-muted-foreground">Relevance:</span>{' '}
                      {effectiveCompanyIntel.relevance_note}
                    </p>
                  </div>
                  {effectiveCompanyIntel.signals.length ? (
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
                          target="_blank"
                          rel="noreferrer"
                        >
                          Source link
                        </a>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-muted-foreground">No signals returned.</p>
                  )}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No company signals yet.</p>
              )}
            </div>
          ) : null}

          {activeTab === 'communication' ? (
            <div className="space-y-4">
              <div className="flex flex-wrap gap-3">
                <Button
                  onClick={onGenerateCoverLetter}
                  disabled={coverLetterMutation.isPending || !canGenerateCommunication}
                >
                  {coverLetterMutation.isPending ? 'Generating...' : 'Generate Cover Letter'}
                </Button>
                <Button
                  onClick={onGenerateColdMessage}
                  disabled={coldMessageMutation.isPending || !canGenerateCommunication}
                  variant="outline"
                >
                  {coldMessageMutation.isPending ? 'Generating...' : 'Generate Cold Message'}
                </Button>
              </div>
              <GateNotice message={communicationGateMessage} />
              {communicationValidationError ? (
                <p className="text-sm text-destructive">{communicationValidationError}</p>
              ) : null}
              {coverLetterMutation.error ? (
                <p className="text-sm text-destructive">{renderError(coverLetterMutation.error)}</p>
              ) : null}
              {coldMessageMutation.error ? (
                <p className="text-sm text-destructive">{renderError(coldMessageMutation.error)}</p>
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
                      <p className="whitespace-pre-wrap rounded border border-border p-2">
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
                      <p className="whitespace-pre-wrap rounded border border-border p-2">
                        {effectiveColdMessage.content}
                      </p>
                    </div>
                  ) : (
                    <p className="text-sm text-muted-foreground">No cold message generated yet.</p>
                  )}
                </div>
              </div>
            </div>
          ) : null}

          {activeTab === 'interview' ? (
            <div className="space-y-4">
              <Button
                onClick={onGenerateInterviewPrep}
                disabled={interviewPrepMutation.isPending || !canGenerateInterviewPrep}
              >
                {interviewPrepMutation.isPending
                  ? 'Generating interview prep...'
                  : 'Generate Interview Prep Package'}
              </Button>
              <GateNotice message={interviewGateMessage} />
              {interviewPrepValidationError ? (
                <p className="text-sm text-destructive">{interviewPrepValidationError}</p>
              ) : null}
              {interviewPrepMutation.error ? (
                <p className="text-sm text-destructive">{renderError(interviewPrepMutation.error)}</p>
              ) : null}
              {effectiveInterviewArtifact ? (
                <div className="rounded-lg border border-border bg-background p-3 text-sm">
                  <p>
                    <span className="text-muted-foreground">Artifact version:</span>{' '}
                    {effectiveInterviewArtifact.version}
                  </p>
                  <p>
                    <span className="text-muted-foreground">Created:</span>{' '}
                    {formatDate(effectiveInterviewArtifact.created_at)}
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
            </div>
          ) : null}
        </article>
      </section>
    </main>
  )
}
