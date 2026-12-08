import { Info } from 'lucide-react';

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-md border border-dashed border-border-light px-4 py-10 text-center dark:border-border-dark">
      <Info className="mb-2 h-6 w-6 text-muted-light dark:text-muted-dark" />
      <p className="text-sm text-muted-light dark:text-muted-dark">{message}</p>
    </div>
  );
}
