"use client";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { ApplicantForm } from "@/components/applicant-form";
import { ErrorState, LoadingState } from "@/components/states";
export default function EditPage(){const id=Number(useParams<{id:string}>().id);const q=useQuery({queryKey:["applicant",id],queryFn:()=>api.applicant(id)});return q.isPending?<LoadingState/>:q.error?<ErrorState error={q.error}/>:<ApplicantForm applicant={q.data}/>}
