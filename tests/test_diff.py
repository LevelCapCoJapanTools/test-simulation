"""test_diff — diff モジュールのユニットテスト."""

from __future__ import annotations

from simulation.diff import compute_diff


class TestComputeDiff:
    """compute_diff のテスト."""

    def test_addition(self) -> None:
        """desired に存在し current にないファイルは addition になること (正常系)."""
        desired = {"AGENTS.md": "# AGENTS\n"}
        current: dict[str, str] = {}
        result = compute_diff(desired, current)
        assert result.additions == ["AGENTS.md"]
        assert result.modifications == []
        assert result.deletions == []

    def test_deletion(self) -> None:
        """current にあり desired にないファイルは deletion になること (正常系, § 14.3)."""
        desired: dict[str, str] = {}
        current = {"AGENTS.md": "# AGENTS\n"}
        result = compute_diff(desired, current)
        assert result.additions == []
        assert result.modifications == []
        assert result.deletions == ["AGENTS.md"]

    def test_modification(self) -> None:
        """同一パスで内容が異なる場合は modification になること (正常系, § 14.2)."""
        desired = {"AGENTS.md": "# AGENTS v2\n"}
        current = {"AGENTS.md": "# AGENTS v1\n"}
        result = compute_diff(desired, current)
        assert result.additions == []
        assert result.modifications == ["AGENTS.md"]
        assert result.deletions == []

    def test_no_change(self) -> None:
        """内容が同一なら変更なしであること."""
        content = "# AGENTS\n"
        desired = {"AGENTS.md": content}
        current = {"AGENTS.md": content}
        result = compute_diff(desired, current)
        assert not result.has_changes

    def test_mixed(self) -> None:
        """追加・変更・削除が混在する場合の分類が正しいこと."""
        desired = {
            "new.md": "new content",
            "modified.md": "new version",
        }
        current = {
            "modified.md": "old version",
            "obsolete.md": "old content",
        }
        result = compute_diff(desired, current)
        assert result.additions == ["new.md"]
        assert result.modifications == ["modified.md"]
        assert result.deletions == ["obsolete.md"]
        assert result.total_changes == 3

    def test_total_changes(self) -> None:
        """total_changes が正しく集計されること."""
        desired = {"a.md": "A", "b.md": "B"}
        current: dict[str, str] = {}
        result = compute_diff(desired, current)
        assert result.total_changes == 2

    def test_empty_both(self) -> None:
        """両方空なら変更なしであること."""
        result = compute_diff({}, {})
        assert not result.has_changes
        assert result.total_changes == 0
