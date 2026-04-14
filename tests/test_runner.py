"""test_runner — runner モジュール（シナリオ実行）のテスト."""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation.runner import run_scenario


class TestRunScenario:
    """run_scenario のテスト (シナリオ YAML 経由の結合テスト)."""

    def test_scenario_01_ssot_core_new_apply(
        self, scenarios_dir: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """シナリオ 01: ssot-core react-app 新規適用 (正常系)."""
        result = run_scenario(
            scenarios_dir / "normal" / "scenario_01_ssot_core_new_apply.yaml",
            catalog_base,
            target_base,
        )
        assert result.passed, f"シナリオ失敗: {result.failure_reasons}"
        assert result.diff_result.additions != []
        assert result.diff_result.deletions == []

    def test_scenario_02_skills_core_new_apply(
        self, scenarios_dir: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """シナリオ 02: skills-core 新規適用 (正常系)."""
        result = run_scenario(
            scenarios_dir / "normal" / "scenario_02_skills_core_new_apply.yaml",
            catalog_base,
            target_base,
        )
        assert result.passed, f"シナリオ失敗: {result.failure_reasons}"

    def test_scenario_03_deletion(
        self, scenarios_dir: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """シナリオ 03: 不要ファイルの削除 (正常系)."""
        result = run_scenario(
            scenarios_dir / "normal" / "scenario_03_deletion.yaml",
            catalog_base,
            target_base,
        )
        assert result.passed, f"シナリオ失敗: {result.failure_reasons}"
        assert result.diff_result.deletions != []

    def test_scenario_04_missing_include(
        self, scenarios_dir: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """シナリオ 04: 存在しない include パスの警告 (異常系)."""
        result = run_scenario(
            scenarios_dir / "abnormal" / "scenario_04_missing_include.yaml",
            catalog_base,
            target_base,
        )
        assert result.passed, f"シナリオ失敗: {result.failure_reasons}"
        assert result.expand_result.warnings != []

    def test_scenario_05_empty_include(
        self, scenarios_dir: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """シナリオ 05: 空 include セット (異常系)."""
        result = run_scenario(
            scenarios_dir / "abnormal" / "scenario_05_empty_include.yaml",
            catalog_base,
            target_base,
        )
        assert result.passed, f"シナリオ失敗: {result.failure_reasons}"
        assert not result.diff_result.has_changes

    def test_invalid_scenario_path_raises(
        self, tmp_path: Path, catalog_base: Path, target_base: Path
    ) -> None:
        """存在しないシナリオファイルを渡すと例外が送出されること."""
        with pytest.raises(FileNotFoundError):
            run_scenario(tmp_path / "nonexistent.yaml", catalog_base, target_base)
