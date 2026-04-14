"""test_set_expander — set_expander モジュールのユニットテスト."""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation.set_expander import (
    SetDefinition,
    expand_distribution_root,
    expand_set,
)


class TestExpandSet:
    """expand_set のテスト."""

    def test_basic_glob(self, catalog_base: Path) -> None:
        """glob パターンに一致するファイルが返ること (正常系)."""
        set_def = SetDefinition(include=[".github/instructions/**"])
        result = expand_set(set_def, catalog_base / "skills-core")
        assert ".github/instructions/coding.instructions.md" in result.files
        assert result.warnings == []

    def test_no_match_returns_warning(self, catalog_base: Path) -> None:
        """一致ファイルがない場合は警告を返しエラーにならないこと (異常系, § 15.4)."""
        set_def = SetDefinition(include=[".github/nonexistent/**"])
        result = expand_set(set_def, catalog_base / "skills-core")
        assert result.files == []
        assert len(result.warnings) == 1
        assert ".github/nonexistent/**" in result.warnings[0]

    def test_empty_include_returns_empty(self, catalog_base: Path) -> None:
        """include が空のとき、ファイルなし・警告なしであること (§ 15.5)."""
        set_def = SetDefinition(include=[])
        result = expand_set(set_def, catalog_base / "skills-core")
        assert result.files == []
        assert result.warnings == []

    def test_invalid_catalog_dir_raises(self, tmp_path: Path) -> None:
        """存在しない catalog_dir を渡すと ValueError が送出されること."""
        set_def = SetDefinition(include=["**"])
        with pytest.raises(ValueError, match="catalog_dir が存在しません"):
            expand_set(set_def, tmp_path / "nonexistent")

    def test_dedupe_multiple_patterns(self, catalog_base: Path) -> None:
        """同一ファイルに複数パターンが一致しても重複しないこと (dedupe)."""
        set_def = SetDefinition(
            include=[
                ".github/instructions/**",
                ".github/instructions/coding.instructions.md",
            ]
        )
        result = expand_set(set_def, catalog_base / "skills-core")
        assert result.files.count(".github/instructions/coding.instructions.md") == 1


class TestExpandDistributionRoot:
    """expand_distribution_root のテスト."""

    def test_expands_all_files(self, catalog_base: Path) -> None:
        """distribution_root 配下の全ファイルが返ること (正常系, § 17)."""
        dist_root = catalog_base / "ssot-core" / "react-app"
        result = expand_distribution_root(dist_root)
        assert "AGENTS.md" in result.files
        assert ".github/copilot-instructions.md" in result.files
        assert ".github/copilot/00-index.md" in result.files
        assert result.warnings == []

    def test_nonexistent_root_returns_warning(self, tmp_path: Path) -> None:
        """存在しない distribution_root は警告を返しエラーにならないこと."""
        result = expand_distribution_root(tmp_path / "nonexistent")
        assert result.files == []
        assert len(result.warnings) == 1
        assert "distribution_root が存在しません" in result.warnings[0]
