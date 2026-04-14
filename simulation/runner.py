"""runner — シナリオを読み込み dry-run でシミュレーションを実行する.

仕様参照: docs/ssot-distribution-system-spec-final-2026-04-06.md
制約:
  - 本番処理を呼ばない
  - controller を直接実行しない
  - モック実行 / dry-run のみ
  - GitHub API 操作は行わない
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from simulation.diff import DiffResult, compute_diff
from simulation.set_expander import (
    ExpandResult,
    SetDefinition,
    expand_distribution_root,
    expand_set,
)

logger = logging.getLogger(__name__)


@dataclass
class ScenarioExpected:
    """シナリオの期待値."""

    additions: int = 0
    modifications: int = 0
    deletions: int = 0
    warnings: list[str] = field(default_factory=list)


@dataclass
class SimulationResult:
    """シミュレーション実行結果."""

    scenario_name: str
    expand_result: ExpandResult
    diff_result: DiffResult
    passed: bool
    failure_reasons: list[str] = field(default_factory=list)


def _load_yaml(path: Path) -> dict[str, Any]:
    """YAML ファイルを安全に読み込む."""
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"YAML のルートがマッピングではありません: {path}")
    return data


def _read_files(base_dir: Path, paths: list[str]) -> dict[str, str]:
    """base_dir 配下の指定パスのファイル内容を読み込む."""
    result: dict[str, str] = {}
    for rel in paths:
        full = base_dir / rel
        if full.is_file():
            result[rel] = full.read_text(encoding="utf-8")
        else:
            logger.warning("ファイルが存在しません: %s", full)
    return result


def run_scenario(scenario_path: Path, catalog_base: Path, target_base: Path) -> SimulationResult:
    """シナリオ YAML を読み込み、dry-run シミュレーションを実行する.

    Args:
        scenario_path: シナリオ YAML ファイルのパス。
        catalog_base: カタログのベースディレクトリ (fixture)。
        target_base: ターゲット repo のベースディレクトリ (fixture)。

    Returns:
        SimulationResult: シミュレーション結果。
    """
    data = _load_yaml(scenario_path)
    scenario_name: str = data.get("name", scenario_path.stem)

    # --- セット定義の読み込み ---
    set_section: dict[str, Any] = data.get("set", {})
    catalog_dir_rel: str | None = set_section.get("catalog_dir")
    distribution_root_rel: str | None = set_section.get("distribution_root")
    include_patterns: list[str] = set_section.get("include", [])

    # --- セット展開 ---
    if distribution_root_rel is not None:
        # ssot-core 専用: distribution_root 全展開
        dist_root = catalog_base / distribution_root_rel
        expand_result = expand_distribution_root(dist_root)
    elif catalog_dir_rel is not None:
        # 一般 SSOT: include/glob 展開
        catalog_dir = catalog_base / catalog_dir_rel
        set_def = SetDefinition(include=include_patterns)
        expand_result = expand_set(set_def, catalog_dir)
    else:
        # catalog_dir も distribution_root もない場合は空セット
        expand_result = ExpandResult(
            files=[], warnings=["set.catalog_dir または set.distribution_root が未指定です"]
        )

    # --- カタログからファイル内容を取得 (desired state) ---
    if distribution_root_rel is not None:
        desired_base = catalog_base / distribution_root_rel
    elif catalog_dir_rel is not None:
        desired_base = catalog_base / catalog_dir_rel
    else:
        desired_base = catalog_base

    desired_state = _read_files(desired_base, expand_result.files)

    # --- ターゲット repo の現在状態を取得 (current state) ---
    current_files_section: list[str] = data.get("current_target_files", [])
    current_state = _read_files(target_base, current_files_section)

    # --- 差分計算 ---
    diff_result = compute_diff(desired_state, current_state)

    # --- 期待値との照合 ---
    expected_section: dict[str, Any] = data.get("expected", {})
    expected = ScenarioExpected(
        additions=expected_section.get("additions", 0),
        modifications=expected_section.get("modifications", 0),
        deletions=expected_section.get("deletions", 0),
        warnings=expected_section.get("warnings", []),
    )

    failure_reasons: list[str] = []

    if len(diff_result.additions) != expected.additions:
        failure_reasons.append(
            f"additions: 期待={expected.additions}, 実際={len(diff_result.additions)}"
        )
    if len(diff_result.modifications) != expected.modifications:
        failure_reasons.append(
            f"modifications: 期待={expected.modifications}, 実際={len(diff_result.modifications)}"
        )
    if len(diff_result.deletions) != expected.deletions:
        failure_reasons.append(
            f"deletions: 期待={expected.deletions}, 実際={len(diff_result.deletions)}"
        )
    for expected_warning in expected.warnings:
        if not any(expected_warning in w for w in expand_result.warnings):
            failure_reasons.append(f"期待する警告が見つかりません: {expected_warning!r}")

    return SimulationResult(
        scenario_name=scenario_name,
        expand_result=expand_result,
        diff_result=diff_result,
        passed=len(failure_reasons) == 0,
        failure_reasons=failure_reasons,
    )
