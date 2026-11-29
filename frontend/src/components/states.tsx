export function LoadingState() { return <div className="rounded-xl border bg-white p-8 text-center text-text/60">Loading…</div>; }
export function ErrorState({ error }: { error: Error }) { return <div role="alert" className="rounded-xl border border-primary/30 bg-primary/5 p-5 text-primary">{error.message}</div>; }
export function EmptyState({ children }: { children: React.ReactNode }) { return <div className="rounded-xl border border-dashed bg-white p-10 text-center text-text/60">{children}</div>; }
export function DecisionBadge({ approved }: { approved: boolean }) { return <span className={`rounded-full px-2.5 py-1 text-xs font-bold ${approved ? "bg-emerald-100 text-emerald-800" : "bg-red-100 text-red-800"}`}>{approved ? "Approved" : "Declined"}</span>; }
