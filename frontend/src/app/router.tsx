import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import App from '@/App'
import { PageLoadingSkeleton } from '@/components/feedback/loading-panels'

const IndexPage = lazy(() =>
  import('@/features/workspace/pages/index-page').then((module) => ({
    default: module.IndexPage,
  })),
)
const WorkspacePage = lazy(() =>
  import('@/features/workspace/pages/workspace-page').then((module) => ({
    default: module.WorkspacePage,
  })),
)
const ResumePage = lazy(() =>
  import('@/features/workspace/pages/resume-page').then((module) => ({
    default: module.ResumePage,
  })),
)
const AnalysisPage = lazy(() =>
  import('@/features/workspace/pages/analysis-page').then((module) => ({
    default: module.AnalysisPage,
  })),
)

export function AppRouter() {
  const fallback = <PageLoadingSkeleton />

  return (
    <Routes>
      <Route path="/" element={<App />}>
        <Route
          index
          element={
            <Suspense fallback={fallback}>
              <IndexPage />
            </Suspense>
          }
        />
        <Route
          path="workspace"
          element={
            <Suspense fallback={fallback}>
              <WorkspacePage />
            </Suspense>
          }
        />
        <Route
          path="resume"
          element={
            <Suspense fallback={fallback}>
              <ResumePage />
            </Suspense>
          }
        />
        <Route
          path="analysis"
          element={
            <Suspense fallback={fallback}>
              <AnalysisPage />
            </Suspense>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
