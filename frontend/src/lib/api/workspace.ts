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
