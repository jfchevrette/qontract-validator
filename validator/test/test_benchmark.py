import json
from io import StringIO
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from validator.benchmark import generate_synthetic_dataset, main, run_benchmark

if TYPE_CHECKING:
    from pathlib import Path


def test_synthetic_benchmark_runs_cleanly(tmp_path: Path) -> None:
    s_dir, gql_file, d_dir, r_dir = generate_synthetic_dataset(
        tmp_path, num_datafiles=30, num_resources=5
    )
    report = run_benchmark(
        schema_dir=s_dir,
        graphql_schema_file=gql_file,
        data_dir=d_dir,
        resource_dir=r_dir,
        runs=1,
        thread_pool_size=2,
    )
    assert report.num_datafiles == 30  # ruff: ignore[magic-value-comparison]
    assert report.num_resources == 5  # ruff: ignore[magic-value-comparison]
    assert report.bundle_bytes > 0
    assert report.bundler.median_s >= 0
    assert report.validator.median_s >= 0


def test_benchmark_main_json_and_threshold_failure() -> None:
    out = StringIO()
    err = StringIO()
    with (
        patch("sys.stdout", out),
        patch("sys.stderr", err),
        pytest.raises(SystemExit) as excinfo,
    ):
        main([
            "--runs",
            "1",
            "--datafiles",
            "20",
            "--resources",
            "5",
            "--json",
            "--max-bundler-seconds",
            "0.0",
        ])

    assert excinfo.value.code == 1
    payload = json.loads(out.getvalue())
    assert payload["num_datafiles"] == 20  # ruff: ignore[magic-value-comparison]
    assert "FAIL: bundler median" in err.getvalue()
