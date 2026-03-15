import { Component, type ErrorInfo, type ReactNode } from 'react'

import { Button } from '@/components/ui/button'

type AppErrorBoundaryProps = {
  children: ReactNode
}

type AppErrorBoundaryState = {
  hasError: boolean
  message: string
}

export class AppErrorBoundary extends Component<AppErrorBoundaryProps, AppErrorBoundaryState> {
  state: AppErrorBoundaryState = {
    hasError: false,
    message: '',
  }

  static getDerivedStateFromError(error: Error): AppErrorBoundaryState {
    return {
      hasError: true,
      message: error.message || 'Unexpected rendering error.',
    }
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('AppErrorBoundary', error, errorInfo)
  }

  private onReload = () => {
    window.location.reload()
  }

  render() {
    if (!this.state.hasError) return this.props.children

    return (
      <main className="mx-auto w-full max-w-3xl px-6 py-12">
        <div className="rounded-xl border border-destructive/40 bg-card p-6 shadow-sm">
          <h1 className="text-xl font-semibold">Unexpected UI error</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            The current view crashed while rendering. Reload the page and continue from your
            workspace.
          </p>
          <p className="mt-3 rounded bg-muted p-2 font-mono text-xs">{this.state.message}</p>
          <div className="mt-4">
            <Button onClick={this.onReload}>Reload page</Button>
          </div>
        </div>
      </main>
    )
  }
}
