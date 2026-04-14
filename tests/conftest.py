"""pytest 共通フィクスチャ."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def catalog_base() -> Path:
    """ダミーカタログのベースディレクトリを返す."""
    return Path(__file__).parent.parent / "fixtures" / "dummy-catalog"


@pytest.fixture
def target_base() -> Path:
    """ダミーターゲット repo のベースディレクトリを返す."""
    return Path(__file__).parent.parent / "fixtures" / "dummy-target"


@pytest.fixture
def scenarios_dir() -> Path:
    """シナリオディレクトリを返す."""
    return Path(__file__).parent.parent / "scenarios"
