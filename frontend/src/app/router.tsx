import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import App from '@/App'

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
  return (
    <Routes>
      <Route path="/" element={<App />}>
        <Route
          index
          element={
            <Suspense fallback={<p className="mx-auto max-w-6xl px-6 py-10 text-sm">Loading...</p>}>
              <IndexPage />
            </Suspense>
          }
        />
        <Route
          path="workspace"
          element={
            <Suspense fallback={<p className="mx-auto max-w-6xl px-6 py-10 text-sm">Loading...</p>}>
              <WorkspacePage />
            </Suspense>
          }
        />
        <Route
          path="resume"
          element={
            <Suspense fallback={<p className="mx-auto max-w-6xl px-6 py-10 text-sm">Loading...</p>}>
              <ResumePage />
            </Suspense>
          }
        />
        <Route
          path="analysis"
          element={
            <Suspense fallback={<p className="mx-auto max-w-6xl px-6 py-10 text-sm">Loading...</p>}>
              <AnalysisPage />
            </Suspense>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
