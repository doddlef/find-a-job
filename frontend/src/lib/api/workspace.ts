import { apiRequest } from './client'

export type WorkflowProgress = 'pending' | 'done'

export type WorkflowStepState = {
  step: string
  progress: WorkflowProgress
  updated_at: string
}

export type ApplicationWorkspace = {
  application_id: string
  target_role: string
  company_name: string
  created_at: string
  resume?: ResumeSelection
  job_description_analysis?: JobDescriptionAnalysis
  resume_polish_result?: ResumePolishResult
  company_intel?: CompanyIntel
  artifacts: GeneratedArtifact[]
  workflow_state: WorkflowStepState[]
}

export type WorkflowStateResponse = {
  application_id: string
  workflow_state: WorkflowStepState[]
}

export type CreateWorkspaceRequest = {
  target_role: string
  company_name: string
}

export type ResumeSource = 'upload' | 'pre_stored'

export type ResumeSelection = {
  resume_id: string
  source: ResumeSource
  raw_text?: string | null
  file_name?: string | null
  mime_type?: string | null
  file_size_bytes?: number | null
}

export type ResumeSelectUploadRequest = {
  source: 'upload'
  raw_text?: string
  file_name?: string
}

export type ResumeSelectPreStoredRequest = {
  source: 'pre_stored'
  resume_id: string
}

export type ResumeSelectRequest = ResumeSelectUploadRequest | ResumeSelectPreStoredRequest

export type JobRequirement = {
  text: string
  priority: string
}

export type JobDescriptionAnalysis = {
  salary?: string | null
  location?: string | null
  requirements: JobRequirement[]
  responsibilities: string[]
  keywords: string[]
  suggestion_rate: number
  suggestion_reason: string
}

export type JobDescriptionAnalyzeRequest = {
  jd_text: string
}

export type JobDescriptionAnalysisResult = {
  application_id: string
  analysis: JobDescriptionAnalysis
}

export type ResumePolishResult = {
  profile_gaps: string[]
  improvement_points: string[]
}

export type ResumeExportPdfResult = {
  application_id: string
  file_name: string
  mime_type: string
  content_base64: string
}

export type CompanySignal = {
  title: string
  summary: string
  source_url: string
  published_at: string
}

export type CompanyIntel = {
  company_name: string
  relevance_note: string
  signals: CompanySignal[]
}

export type CompanyIntelResult = {
  application_id: string
  intel: CompanyIntel
}

export type ArtifactType = 'cover_letter' | 'cold_message' | 'interview_prep'

export type GeneratedArtifact = {
  artifact_id: string
  application_id: string
  artifact_type: ArtifactType
  step_name: string
  content: string
  version: number
  created_at: string
}

export type InterviewPrepPackage = {
  classic_questions: string[]
  role_specific_questions: string[]
  star_story_prompts: string[]
  questions_for_interviewer: string[]
  prep_notes: string[]
}

export type InterviewPrepResult = {
  application_id: string
  interview_prep: InterviewPrepPackage
  artifact: GeneratedArtifact
}

export function createWorkspace(payload: CreateWorkspaceRequest) {
  return apiRequest<ApplicationWorkspace>('/applications', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getWorkspace(applicationId: string) {
  return apiRequest<ApplicationWorkspace>(`/applications/${applicationId}`)
}

export function getWorkflowState(applicationId: string) {
  return apiRequest<WorkflowStateResponse>(`/applications/${applicationId}/workflow-state`)
}

export function selectResumeSource(applicationId: string, payload: ResumeSelectRequest) {
  return apiRequest<ApplicationWorkspace>(`/applications/${applicationId}/resume/select`, {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function uploadResumeFile(applicationId: string, file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return apiRequest<ApplicationWorkspace>(`/applications/${applicationId}/resume/upload`, {
    method: 'POST',
    body: formData,
  })
}

export function analyzeJobDescription(
  applicationId: string,
  payload: JobDescriptionAnalyzeRequest,
) {
  return apiRequest<JobDescriptionAnalysisResult>(
    `/applications/${applicationId}/job-descriptions/analyze`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
  )
}

export function polishResume(applicationId: string) {
  return apiRequest<ResumePolishResult>(`/applications/${applicationId}/resumes/polish`, {
    method: 'POST',
  })
}

export function exportPolishedResumePdf(applicationId: string) {
  return apiRequest<ResumeExportPdfResult>(`/applications/${applicationId}/resumes/export-pdf`, {
    method: 'POST',
  })
}

export function fetchCompanyIntel(applicationId: string) {
  return apiRequest<CompanyIntelResult>(`/applications/${applicationId}/company-intel/fetch`, {
    method: 'POST',
  })
}

export function generateCoverLetter(applicationId: string) {
  return apiRequest<GeneratedArtifact>(
    `/applications/${applicationId}/artifacts/cover-letter/generate`,
    {
      method: 'POST',
    },
  )
}

export function generateColdMessage(applicationId: string) {
  return apiRequest<GeneratedArtifact>(
    `/applications/${applicationId}/artifacts/cold-message/generate`,
    {
      method: 'POST',
    },
  )
}

export function generateInterviewPrep(applicationId: string) {
  return apiRequest<InterviewPrepResult>(`/applications/${applicationId}/interview-prep/generate`, {
    method: 'POST',
  })
}
