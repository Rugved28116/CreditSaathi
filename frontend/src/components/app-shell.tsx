"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Scale } from "lucide-react";
import { cn } from "@/lib/utils";

const links = [["/", "New assessment"], ["/applicants", "Applicants"], ["/overview", "Overview"], ["/fairness", "Fairness"], ["/transfer", "Transfer"], ["/access", "Demo access"]];
export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return <><header className="border-b bg-white/90"><div className="mx-auto flex max-w-7xl items-center gap-6 px-6 py-4"><Link href="/" className="flex items-center gap-2 font-bold text-primary"><Scale className="size-6"/>CreditSaathi</Link><nav className="flex flex-wrap gap-1">{links.map(([href,label]) => <Link key={href} href={href} className={cn("rounded-lg px-3 py-2 text-sm font-medium hover:bg-card", pathname === href && "bg-card text-primary")}>{label}</Link>)}</nav></div></header><main className="mx-auto min-h-[calc(100vh-74px)] max-w-7xl px-6 py-8">{children}</main></>;
}
