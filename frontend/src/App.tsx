import { Sparkles } from 'lucide-react'

import { Button } from '@/components/ui/button'

function App() {
  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl items-center justify-center px-6 py-16">
      <section className="w-full rounded-xl border border-border bg-card p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-2 text-sm text-muted-foreground">
          <Sparkles className="h-4 w-4" />
          <span>Frontend initialized</span>
        </div>
        <h1 className="mb-3 text-3xl font-semibold tracking-tight text-foreground">
          Job Copilot Workspace
        </h1>
        <p className="mb-8 max-w-2xl text-muted-foreground">
          Vite + React + TypeScript + Tailwind CSS v4 + Shadcn UI is ready. Build
          feature modules for JD analysis, resume polish, company signals, and
          interview prep on top of this baseline.
        </p>
        <div className="flex flex-wrap gap-3">
          <Button>Start Building</Button>
          <Button variant="outline">View API Contracts</Button>
        </div>
      </section>
    </main>
  )
}

export default App
