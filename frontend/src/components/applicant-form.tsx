"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { useForm, UseFormRegister } from "react-hook-form";
import { z } from "zod";
import { api, Applicant, FieldMeta } from "@/lib/api";
import { ErrorState, LoadingState } from "./states";
type FormValues = Record<string, unknown>;
function schemaFor(fields: FieldMeta[]) { return z.record(z.string(), z.unknown()).superRefine((values, ctx) => fields.filter(f => f.type !== "calculated").forEach(field => { const value = values[field.name]; if ((value === "" || value == null) && !field.nullable) ctx.addIssue({ code: "custom", path: [field.name], message: `${field.label} is required` }); if (typeof value === "number" && ((field.min != null && value < field.min) || (field.max != null && value > field.max))) ctx.addIssue({ code: "custom", path: [field.name], message: `Enter ${field.min} to ${field.max}` }); })); }
function existingValues(a: Applicant): FormValues { return { name_tag: a.identity.name_tag, ...a.inputs.values, date_of_birth: a.audit.date_of_birth, state: a.audit.state, ...a.audit.fairness_attributes, ...a.audit.traditional_inputs }; }
export function ApplicantForm({ applicant }: { applicant?: Applicant }) {
  const router = useRouter(), queryClient = useQueryClient(); const [step, setStep] = useState(1);
  const metadata = useQuery({ queryKey: ["metadata"], queryFn: api.metadata });
  const schema = useMemo(() => schemaFor(metadata.data?.fields ?? []), [metadata.data]);
  const { register, handleSubmit, reset, trigger, formState: { errors } } = useForm<FormValues>({ resolver: zodResolver(schema), defaultValues: applicant ? existingValues(applicant) : {} });
  useEffect(() => { if (applicant) reset(existingValues(applicant)); }, [applicant, reset]);
  const mutation = useMutation({ mutationFn: (values: FormValues) => applicant ? api.update(applicant.id, values) : api.create(values), onSuccess: async saved => { await queryClient.invalidateQueries(); router.push(`/applicants/${saved.id}`); } });
  if (metadata.isPending) return <LoadingState/>; if (metadata.error) return <ErrorState error={metadata.error}/>;
  const fields = metadata.data.fields.filter(f => f.step === step && f.type !== "calculated");
  const advance = async () => { if (await trigger(fields.map(f => f.name))) setStep(s => Math.min(4, s + 1)); };
  return <form onSubmit={handleSubmit(v => mutation.mutate(v))} className="space-y-6"><div className="flex items-center justify-between"><div><p className="text-sm font-semibold text-secondary">Step {step} of 4</p><h1 className="text-3xl font-bold text-primary">{metadata.data.steps[String(step)]}</h1></div><div className="flex gap-2">{[1,2,3,4].map(n => <span key={n} className={`h-2 w-10 rounded-full ${n <= step ? "bg-accent" : "bg-border"}`}/>)}</div></div>{step === 4 && <p className="rounded-xl bg-secondary/5 p-4 text-sm text-secondary">{metadata.data.step_4_note}</p>}<div className="grid gap-5 rounded-2xl border bg-white p-6 md:grid-cols-2">{fields.map(field => <Field key={field.name} field={field} register={register} error={errors[field.name]?.message as string | undefined}/>)}</div>{mutation.error && <ErrorState error={mutation.error}/>}<div className="flex justify-between"><button type="button" disabled={step === 1} onClick={() => setStep(s => s - 1)} className="btn-secondary disabled:opacity-40">Back</button>{step < 4 ? <button type="button" onClick={advance} className="btn-primary">Continue</button> : <button disabled={mutation.isPending} className="btn-primary">{mutation.isPending ? "Scoring…" : applicant ? "Save & re-score" : "Calculate assessment"}</button>}</div></form>;
}
function Field({ field, register, error }: { field: FieldMeta; register: UseFormRegister<FormValues>; error?: string }) {
  const checks = field.type === "boolean" || field.type === "switch", inputClass = "mt-1 w-full rounded-lg border bg-white px-3 py-2.5 outline-none focus:ring-2 focus:ring-secondary/30";
  return <label className={checks ? "flex items-start gap-3 rounded-lg border p-4" : "block"}>{checks && <input type="checkbox" className="mt-1 size-4" {...register(field.name)}/>}<span className="block flex-1"><span className="block text-sm font-semibold">{field.label}{field.unit ? ` (${field.unit})` : ""}</span>{field.type === "select" ? <select className={inputClass} defaultValue="" {...register(field.name)}><option value="" disabled>Select…</option>{field.options?.map(o => <option key={o}>{o}</option>)}</select> : !checks && <input className={inputClass} type={field.type === "date" ? "date" : field.type === "text" ? "text" : "number"} min={field.min ?? undefined} max={field.max ?? undefined} {...register(field.name, ["money", "integer", "months"].includes(field.type) ? { setValueAs: v => v === "" && field.nullable ? null : Number(v) } : undefined)}/>} {field.help && <span className="mt-1 block text-xs leading-5 text-text/60">{field.help}</span>}{error && <span className="mt-1 block text-xs text-primary">{error}</span>}</span></label>;
}
