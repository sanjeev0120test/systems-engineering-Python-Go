"""Unit tests for shared lab helpers."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from python.common.config_loader import env, load_service_config, load_yaml
from python.common.logging_setup import JsonFormatter, get_logger, new_trace_id
from python.common.paths import REPO_ROOT, output_path, sample_data_path


def test_repo_root_contains_markers() -> None:
    assert (REPO_ROOT / "README.md").is_file()
    assert (REPO_ROOT / "pyproject.toml").is_file()


def test_sample_data_path_stays_under_sample_data() -> None:
    path = sample_data_path("logs", "access.log")
    assert path == REPO_ROOT / "sample_data" / "logs" / "access.log"
    assert path.is_file()


def test_output_path_creates_parent(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("python.common.paths.REPO_ROOT", tmp_path)
    target = output_path("common_test", "out.txt")
    assert target == tmp_path / "sample_data" / "output" / "common_test" / "out.txt"
    assert target.parent.is_dir()


def test_load_yaml_returns_empty_for_non_mapping(tmp_path: Path) -> None:
    path = tmp_path / "list.yaml"
    path.write_text("- just a list\n", encoding="utf-8")
    assert load_yaml(path) == {}


def test_load_service_config_env_override(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "service.yaml"
    path.write_text("environment: lab\n", encoding="utf-8")
    monkeypatch.setenv("LAB_ENVIRONMENT", "prod")
    config = load_service_config(path)
    assert config["environment"] == "prod"
    assert env("LAB_ENVIRONMENT") == "prod"


def test_new_trace_id_is_16_hex_chars() -> None:
    trace_id = new_trace_id()
    assert len(trace_id) == 16
    int(trace_id, 16)


def test_json_formatter_includes_trace_fields() -> None:
    record = logging.LogRecord(
        name="lab",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="ready",
        args=(),
        exc_info=None,
    )
    record.trace_id = "abc123"
    record.service = "common"
    payload = json.loads(JsonFormatter().format(record))
    assert payload["message"] == "ready"
    assert payload["trace_id"] == "abc123"
    assert payload["service"] == "common"


def test_get_logger_writes_without_propagating() -> None:
    logger = get_logger("python.common.test", json_logs=True)
    assert logger.propagate is False
    assert logger.handlers
