from sqlalchemy import inspect


def test_applicants_table_is_initialized(test_engine) -> None:
    inspector = inspect(test_engine)
    assert "applicants" in inspector.get_table_names()

    columns = {column["name"] for column in inspector.get_columns("applicants")}
    assert columns == {
        "id",
        "name_tag",
        "inputs",
        "audit",
        "cs_pd",
        "cs_score",
        "cs_decision",
        "cs_why",
        "trad_decision",
        "trad_why",
        "transfer",
        "model_version",
        "warnings",
        "created_at",
        "updated_at",
    }
