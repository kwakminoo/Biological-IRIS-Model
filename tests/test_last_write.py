"""Check input-only prediction and archived split reproduction."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from scripts.last_write import predict

ROOT = Path(__file__).resolve().parents[1]


def test_last_write_ignores_query_and_distractors():
    # First two streams ask opposite questions about identical histories.
    commands = np.array([[3, 4, 3, 0, 5], [3, 4, 3, 0, 6], [3, 4, 1, 2, 5]])
    x = np.zeros((3, 5, 11))
    x[:, :, 4:] = np.eye(7)[commands]
    x[:, :, :4] = -1
    x[:, 1, :4] = [1, -1, 1, -1]
    x[:, 2, :4] = [-1, 1, -1, 1]
    x[:, -1, :4] = 1
    np.testing.assert_array_equal(predict(x), [[0, 1, 0, 1], [0, 1, 0, 1], [1, 0, 1, 0]])


def test_missing_write_is_not_a_valid_sample():
    with pytest.raises(ValueError, match="contain a write"):
        predict(np.zeros((1, 3, 11)))


def test_replay_from_outside_repo(tmp_path):
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts/last_write.py")],
        cwd=tmp_path, capture_output=True, check=True, text=True,
    )
    assert "17528/32768 (53.49%)" in result.stdout
    assert "older=6.69% newest=100.00%" in result.stdout
    assert "older=18.74% newest=59.60%" in result.stdout
