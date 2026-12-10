export function StatusBadge({ status }: { status: string }) {
  return <span className={`status-tag status-${status.toLowerCase()}`}>{status.replaceAll('_', ' ')}</span>;
}
