from datetime import timedelta

from app.models.applicant import utc_now
from app.repositories import applicants as repository
from tests.factories import applicant_record


def test_repository_crud(session) -> None:
    created = repository.create_applicant(session, applicant_record())
    assert created.id is not None
    assert repository.get_applicant(session, created.id) == created

    updated = repository.update_applicant(session, created, {"name_tag": "Updated Tag"})
    assert updated.name_tag == "Updated Tag"

    repository.delete_applicant(session, updated)
    assert repository.get_applicant(session, created.id) is None


def test_case_insensitive_name_search(session) -> None:
    repository.create_applicant(session, applicant_record("Alpha Customer"))
    repository.create_applicant(session, applicant_record("Beta Customer"))

    results = repository.list_applicants(session, "aLpHa")
    assert [item.name_tag for item in results] == ["Alpha Customer"]


def test_applicants_are_ordered_newest_first(session) -> None:
    older = applicant_record("Older")
    older.created_at = utc_now() - timedelta(days=1)
    newer = applicant_record("Newer")
    repository.create_applicant(session, older)
    repository.create_applicant(session, newer)

    assert [item.name_tag for item in repository.list_applicants(session)] == [
        "Newer",
        "Older",
    ]
