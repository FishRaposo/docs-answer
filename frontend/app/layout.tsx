import "./globals.css";
import type { Metadata } from "next";
import type { ReactNode } from "react";

import { SampleDataBadge } from "@shared/ui";

import { isDemo } from "../lib/api";
import { basePath } from "../lib/base";

export const metadata: Metadata = {
  title: "Docs Answer",
  description:
    "Cited answers and honest refusals over a real public documentation corpus",
};

const NAV = [
  { href: "/", label: "Ask" },
  { href: "/evals/", label: "Evals" },
  { href: "/corpus/", label: "Corpus" },
];

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen font-sans antialiased">
        <header className="border-b border-border">
          <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-3">
            {/* Plain <a> + explicit basePath: <Link> prefetching requests RSC
                payload paths the static export does not emit (404 noise). */}
            <nav aria-label="Main" className="flex items-center gap-5 text-sm">
              <a href={`${basePath}/`} className="font-semibold text-text">
                Docs Answer
              </a>
              {NAV.map((n) => (
                <a key={n.href} href={`${basePath}${n.href}`} className="text-muted hover:text-text">
                  {n.label}
                </a>
              ))}
            </nav>
            {isDemo ? <SampleDataBadge note="static demo, cached answers" /> : null}
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}
