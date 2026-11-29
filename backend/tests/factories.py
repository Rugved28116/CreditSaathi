from app.models.applicant import Applicant


def meena_form() -> dict:
    return {
        "name_tag": "Meena S", "date_of_birth": "1994-02-11", "state": "Maharashtra", "gender": "Woman", "homemaker": False, "employment_type": "Salaried", "loan_amount": 55000, "asset_cost": 72000, "aadhaar": True, "pan": True, "voter_id": False, "driving_licence": True, "passport": False, "no_credit_history": False, "bureau_score": 742,
        "pri_total_loans": 3, "pri_active_loans": 1, "pri_overdue_loans": 0, "pri_outstanding": 85000, "pri_sanctioned": 240000, "pri_disbursed": 230000, "pri_emi": 6500,
        "sec_total_loans": 0, "sec_active_loans": 0, "sec_overdue_loans": 0, "sec_outstanding": 0, "sec_sanctioned": 0, "sec_disbursed": 0, "sec_emi": 0, "new_loans_6m": 0, "missed_payment_loans_6m": 0, "avg_loan_age_months": 16, "credit_history_months": 38, "enquiries": 0,
    }


def ravi_form() -> dict:
    form = meena_form()
    form.update({"name_tag": "Ravi K", "date_of_birth": "1999-04-12", "employment_type": "Self-employed", "loan_amount": 480000, "asset_cost": 620000, "no_credit_history": True, "bureau_score": None, "pri_total_loans": 0, "pri_active_loans": 0, "pri_overdue_loans": 0, "pri_outstanding": 0, "pri_sanctioned": 0, "pri_disbursed": 0, "pri_emi": 0, "avg_loan_age_months": 0, "credit_history_months": 0})
    return form


def applicant_record(name_tag: str = "Test Applicant") -> Applicant:
    return Applicant(name_tag=name_tag, inputs={"values": {}}, audit={"date_of_birth": "1990-01-01", "state": "Test State", "fairness_attributes": {"gender": "Other", "homemaker": False}, "traditional_inputs": {"bureau_score": None}}, cs_pd=0.2, cs_score=700, cs_decision=True, cs_why={"summary": "Test", "raised_score": [], "lowered_score": [], "text": "Test"}, trad_decision=True, trad_why="Test traditional explanation", transfer=None, model_version="test-model", warnings=[])
