from sqlmodel import Session, select
from pydantic import SecretStr

from app.core.config import settings
from app.models.applicant import Applicant
from app.repositories.applicants import create_applicant
from tests.factories import applicant_record, meena_form, ravi_form


def test_empty_list(client):
    assert client.get("/applicants").json() == []


def test_metadata_and_health_show_loaded_model(client):
    assert client.get("/health").json()["ml_model"]["status"] == "loaded"
    assert client.get("/meta/fields").json()["version"] == "1.0"


def test_salaried_scoring_and_audit_separation(client):
    response = client.post("/applicants", json=meena_form())
    assert response.status_code == 201
    body = response.json()
    assert body["transfer"] is None
    assert body["scoring"]["cs_why"]["text"]
    assert body["scoring"]["cs_decision"] == (body["scoring"]["cs_score"] >= 760)
    assert {"bureau_score", "date_of_birth", "state", "gender", "homemaker"}.isdisjoint(body["inputs"]["values"])
    assert body["audit"]["traditional_inputs"]["bureau_score"] == 742


def test_self_employed_transfer_results(client):
    response = client.post("/applicants", json=ravi_form())
    assert response.status_code == 201
    transfer = response.json()["transfer"]
    assert set(transfer["values"]) == {"se_only", "with_transfer"}
    assert transfer["values"]["se_only"]["why"]["text"]


def test_update_rescores(client):
    created = client.post("/applicants", json=meena_form()).json()
    revised = meena_form()
    revised.update({"name_tag": "Meena Updated", "enquiries": 6})
    response = client.put(f"/applicants/{created['id']}", json=revised)
    assert response.status_code == 200
    assert response.json()["identity"]["name_tag"] == "Meena Updated"


def test_invalid_form_is_not_persisted(client, test_engine):
    payload = meena_form()
    payload["unexpected"] = "nope"
    assert client.post("/applicants", json=payload).status_code == 422
    with Session(test_engine) as session:
        assert session.exec(select(Applicant)).all() == []


def test_get_delete_and_test_only_record(client, test_engine):
    assert client.get("/applicants/999").status_code == 404
    with Session(test_engine) as session:
        record = create_applicant(session, applicant_record())
    assert client.get(f"/applicants/{record.id}").status_code == 200
    assert client.delete(f"/applicants/{record.id}").status_code == 204


def test_aggregates_are_empty_then_follow_saved_records(client):
    empty = client.get("/overview").json()
    assert empty["total_applicants"] == 0
    assert empty["creditsaathi"]["approval_rate"] is None
    assert client.get("/fairness").json()["applicants"] == []
    assert client.get("/transfer").json()["applicants"] == []

    salaried = client.post("/applicants", json=meena_form()).json()
    self_employed = client.post("/applicants", json=ravi_form()).json()
    overview = client.get("/overview").json()
    assert overview["total_applicants"] == 2
    assert client.get("/fairness").json()["total_applicants"] == 2
    transfer = client.get("/transfer").json()
    assert transfer["total_self_employed"] == 1
    assert transfer["applicants"][0]["id"] == self_employed["id"]

    client.delete(f"/applicants/{salaried['id']}")
    assert client.get("/overview").json()["total_applicants"] == 1


def test_demo_access_key_protects_applicant_data(client, monkeypatch):
    monkeypatch.setattr(settings, "demo_access_key", SecretStr("test-secret"))
    assert client.get("/applicants").status_code == 401
    assert client.get("/overview").status_code == 401
    assert client.get("/health").status_code == 200
    assert client.get("/meta/fields").status_code == 200
    assert client.get("/applicants", headers={"X-Demo-Key": "test-secret"}).status_code == 200
