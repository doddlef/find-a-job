import { Skeleton } from '@/components/ui/skeleton'

export function PageLoadingSkeleton() {
  return (
    <div className="mx-auto w-full max-w-6xl space-y-4 px-6 py-10">
      <Skeleton className="h-8 w-56" />
      <Skeleton className="h-32 w-full" />
      <Skeleton className="h-64 w-full" />
    </div>
  )
}

export function CardLoadingSkeleton() {
  return (
    <div className="space-y-2 rounded-lg border border-border bg-background p-3">
      <Skeleton className="h-4 w-36" />
      <Skeleton className="h-4 w-4/5" />
      <Skeleton className="h-4 w-2/3" />
    </div>
  )
}
