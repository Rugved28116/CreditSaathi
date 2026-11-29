"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { saveDemoKey } from "@/lib/api";

export default function AccessPage() {
  const [key, setKey] = useState("");
  const router = useRouter();
  function submit(event: FormEvent) {
    event.preventDefault();
    saveDemoKey(key.trim());
    router.push("/applicants");
  }
  return <div className="mx-auto max-w-lg"><form onSubmit={submit} className="card space-y-5"><div><p className="eyebrow">Restricted academic demonstration</p><h1 className="page-title">Demo access</h1><p className="mt-3 text-sm text-text/60">Enter the access key provided by the project owner. It is kept only in this browser tab and is not bundled into the frontend.</p></div><label className="block text-sm font-semibold">Access key<input required type="password" autoComplete="current-password" value={key} onChange={event => setKey(event.target.value)} className="mt-2 w-full rounded-lg border px-3 py-2.5"/></label><button className="btn-primary w-full">Continue</button></form></div>;
}
