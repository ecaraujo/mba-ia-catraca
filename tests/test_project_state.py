import json
import re
from datetime import date
from pathlib import Path

from django.conf import settings

ROOT = Path(settings.BASE_DIR)


def test_project_state_matches_declared_schema_shape():
    schema = json.loads((ROOT / "docs/project-state.schema.json").read_text())
    state = json.loads((ROOT / "docs/project-state.json").read_text())

    assert schema["$schema"].endswith("2020-12/schema")
    assert set(state) == set(schema["required"])
    assert state["sourceBrief"] == "docs/enunciado.md"
    date.fromisoformat(state["lastUpdated"])
    assert {feature["id"] for feature in state["features"]} == {
        f"F0{number}" for number in range(1, 8)
    }

    feature_fields = set(schema["$defs"]["feature"]["required"])
    allowed_statuses = {"specified", "in_progress", "implemented", "approved", "completed"}
    for feature in state["features"]:
        assert set(feature) == feature_fields
        assert feature["status"] in allowed_statuses
        assert re.fullmatch(r"F0[1-7]", feature["id"])
        if feature["latestEvaluationResult"] is None:
            assert feature["evaluatedCommit"] is None
            assert feature["latestEvaluationReport"] is None
            assert feature["status"] not in {"approved", "completed"}
        else:
            assert feature["latestEvaluationResult"] in {"PASS", "FAIL"}
            assert feature["evaluatedCommit"]
            assert feature["latestEvaluationReport"]
        if feature["status"] in {"approved", "completed"}:
            assert feature["latestEvaluationResult"] == "PASS"
