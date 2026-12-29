import { ReactNode } from "react";

export default function Page({ title, updated, children }: { title: string; updated?: string; children: ReactNode }) {
  return (
    <article className="narrow panel">
      <h1 className="h2">{title}</h1>
      {updated && <p className="small text-secondary">Last updated {updated}</p>}
      {children}
    </article>
  );
}
