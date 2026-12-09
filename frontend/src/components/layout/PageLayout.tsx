import type { ReactNode } from 'react';
import { NavBar } from './NavBar';

export function PageLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-slate-50 medisense-shell">
      <NavBar />
      <main className="mx-auto max-w-6xl px-6 py-10">{children}</main>
    </div>
  );
}
