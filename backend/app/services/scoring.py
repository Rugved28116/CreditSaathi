"""Adapter around the ML team's artifact-backed ``Scorer``.

This module deliberately does not duplicate preprocessing, scoring thresholds, or
explanations. Those remain authoritative in ``ml/artifacts/scorer.py``.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any


class ModelNotConfiguredError(RuntimeError):
    """Raised when the required trained artifacts cannot be loaded."""


class FormValidationError(ValueError):
    """Raised when a submitted form differs from features.json."""


PROJECT_ROOT = Path(__file__).resolve().parents[3]
PACKAGED_ARTIFACTS_DIR = Path(__file__).resolve().parents[1] / "ml" / "artifacts"
ARTIFACTS_DIR = PACKAGED_ARTIFACTS_DIR if PACKAGED_ARTIFACTS_DIR.is_dir() else PROJECT_ROOT / "ml" / "artifacts"


class ArtifactScoringService:
    def __init__(self, artifact_dir: Path = ARTIFACTS_DIR) -> None:
        self.artifact_dir = artifact_dir.resolve()
        features_path = self.artifact_dir / "features.json"
        if not features_path.is_file():
            raise ModelNotConfiguredError(f"Missing required artifact: {features_path}")

        try:
            metadata = json.loads(features_path.read_text(encoding="utf-8"))
            fields = metadata["fields"]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ModelNotConfiguredError("features.json is not a valid field manifest.") from exc

        if str(self.artifact_dir) not in sys.path:
            sys.path.insert(0, str(self.artifact_dir))
        try:
            from scorer import Scorer

            self.scorer = Scorer(self.artifact_dir)
        except Exception as exc:
            raise ModelNotConfiguredError(f"Could not load ML artifacts: {exc}") from exc

        self.metadata: dict[str, Any] = metadata
        self.fields: dict[str, dict[str, Any]] = {field["name"]: field for field in fields}
        self.input_names = {
            name for name, field in self.fields.items() if field.get("type") != "calculated"
        }
        self.model_input_names = {
            name for name, field in self.fields.items() if "model" in field.get("used_by", "")
        }
        self.audit_names = {"date_of_birth", "state", "gender", "homemaker"}

    def fields_metadata(self) -> dict[str, Any]:
        """Return the ML team's metadata verbatim for GET /meta/fields."""
        return self.metadata

    def validate_form(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise FormValidationError("Request body must be a JSON object.")

        received = set(payload)
        missing = sorted(self.input_names - received)
        unexpected = sorted(received - self.input_names)
        if missing:
            raise FormValidationError(f"Missing required fields: {', '.join(missing)}.")
        if unexpected:
            raise FormValidationError(f"Unsupported fields: {', '.join(unexpected)}.")

        form: dict[str, Any] = {}
        for name in self.input_names:
            value = payload[name]
            self._validate_field(self.fields[name], value)
            form[name] = value
        return form

    @staticmethod
    def _validate_field(field: dict[str, Any], value: Any) -> None:
        name = field["name"]
        if value is None:
            if field.get("nullable"):
                return
            raise FormValidationError(f"{name} may not be null.")

        field_type = field["type"]
        if field_type in {"boolean", "switch"}:
            if type(value) is not bool:
                raise FormValidationError(f"{name} must be a boolean.")
            return
        if field_type == "text":
            if not isinstance(value, str) or not value.strip():
                raise FormValidationError(f"{name} must be a non-blank string.")
            return
        if field_type == "date":
            if not isinstance(value, str):
                raise FormValidationError(f"{name} must be an ISO-8601 date string.")
            try:
                date.fromisoformat(value)
            except ValueError as exc:
                raise FormValidationError(f"{name} must be an ISO-8601 date string.") from exc
            return
        if field_type == "select":
            if not isinstance(value, str) or value not in field.get("options", []):
                raise FormValidationError(f"{name} must be one of its configured options.")
            return
        if field_type in {"integer", "months"}:
            if type(value) is not int:
                raise FormValidationError(f"{name} must be an integer.")
        elif field_type == "money":
            if type(value) not in {int, float}:
                raise FormValidationError(f"{name} must be a number.")
        else:
            raise FormValidationError(f"Unsupported metadata type for {name}: {field_type}.")

        minimum, maximum = field.get("min"), field.get("max")
        if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
            raise FormValidationError(f"{name} must be between {minimum} and {maximum}.")

    def score(self, form: dict[str, Any]) -> dict[str, Any]:
        return self.scorer.score(form)


_scoring_service: ArtifactScoringService | None = None
_load_error: str | None = None


def load_scoring_service() -> None:
    """Load all XGBoost models once during FastAPI application startup."""
    global _scoring_service, _load_error
    try:
        _scoring_service = ArtifactScoringService()
        _load_error = None
    except ModelNotConfiguredError as exc:
        _scoring_service = None
        _load_error = str(exc)


def require_configured_scoring_service() -> ArtifactScoringService:
    if _scoring_service is None:
        raise ModelNotConfiguredError(_load_error or "ML model has not been loaded.")
    return _scoring_service


def get_model_status() -> tuple[bool, str, str | None]:
    if _scoring_service is None:
        return False, _load_error or "ML model has not been loaded.", None
    return True, "ML models and feature metadata are loaded.", str(
        _scoring_service.metadata.get("version")
    )
