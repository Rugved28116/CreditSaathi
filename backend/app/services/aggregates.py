from collections import defaultdict
from datetime import date
from typing import Any

from sqlmodel import Session

from app.repositories.applicants import list_applicants


def _rate(approved: int, total: int) -> float | None:
    return round(approved / total * 100, 1) if total else None


def overview(session: Session) -> dict[str, Any]:
    rows = list_applicants(session)
    total = len(rows)
    traditional = sum(bool(row.trad_decision) for row in rows)
    ml = sum(bool(row.cs_decision) for row in rows)
    agree = sum(row.trad_decision == row.cs_decision for row in rows)
    return {
        "total_applicants": total,
        "traditional": {"approved": traditional, "declined": total - traditional, "approval_rate": _rate(traditional, total)},
        "creditsaathi": {"approved": ml, "declined": total - ml, "approval_rate": _rate(ml, total)},
        "agreement": {"count": agree, "rate": _rate(agree, total)},
    }


def fairness(session: Session) -> dict[str, Any]:
    rows = list_applicants(session)
    dimensions: dict[str, dict[str, list[bool]]] = {
        "gender": defaultdict(list),
        "homemaker": defaultdict(list),
        "employment_type": defaultdict(list),
        "age_group": defaultdict(list),
        "state": defaultdict(list),
    }
    today = date.today()
    applicants = []
    for row in rows:
        fairness_values = row.audit.get("fairness_attributes", {})
        dob = date.fromisoformat(str(row.audit["date_of_birth"]))
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        values = {
            "gender": str(fairness_values.get("gender", "Not stated")),
            "homemaker": "Yes" if fairness_values.get("homemaker") else "No",
            "employment_type": str(row.inputs.get("values", {}).get("employment_type", "Not stated")),
            "age_group": "Under 30" if age < 30 else "30 and above",
            "state": str(row.audit.get("state", "Not stated")),
        }
        for dimension, group in values.items():
            dimensions[dimension][group].append(bool(row.cs_decision))
        applicants.append({"id": row.id, "name_tag": row.name_tag, "groups": values, "creditsaathi_approved": bool(row.cs_decision), "traditional_approved": bool(row.trad_decision)})

    return {
        "total_applicants": len(rows),
        "audit_only_fields": ["date_of_birth", "state", "gender", "homemaker"],
        "dimensions": {
            dimension: [
                {"group": group, "total": len(decisions), "approved": sum(decisions), "approval_rate": _rate(sum(decisions), len(decisions))}
                for group, decisions in sorted(groups.items())
            ]
            for dimension, groups in dimensions.items()
        },
        "applicants": applicants,
    }


def transfer(session: Session) -> dict[str, Any]:
    rows = [row for row in list_applicants(session) if row.transfer is not None]
    systems = {"traditional": [], "creditsaathi": [], "se_only": [], "with_transfer": []}
    applicants = []
    for row in rows:
        values = {
            "traditional": bool(row.trad_decision),
            "creditsaathi": bool(row.cs_decision),
            "se_only": bool(row.transfer["se_only"]["approved"]),
            "with_transfer": bool(row.transfer["with_transfer"]["approved"]),
        }
        for key, decision in values.items():
            systems[key].append(decision)
        applicants.append({"id": row.id, "name_tag": row.name_tag, "decisions": values, "transfer": row.transfer})
    return {
        "total_self_employed": len(rows),
        "systems": {
            key: {"approved": sum(values), "declined": len(values) - sum(values), "approval_rate": _rate(sum(values), len(values))}
            for key, values in systems.items()
        },
        "applicants": applicants,
    }
