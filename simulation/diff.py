"""diff — desired state と current state の差分を計算する.

仕様参照: docs/ssot-distribution-system-spec-final-2026-04-06.md § 14
制約:
  - 同一パスは上書き (modification)
  - desired state に存在しない既存ファイルは削除対象 (deletion)
  - 新規ファイルは追加対象 (addition)
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DiffResult:
    """差分計算の結果."""

    additions: list[str] = field(default_factory=list)
    modifications: list[str] = field(default_factory=list)
    deletions: list[str] = field(default_factory=list)

    @property
    def total_changes(self) -> int:
        """追加 + 変更 + 削除の合計件数."""
        return len(self.additions) + len(self.modifications) + len(self.deletions)

    @property
    def has_changes(self) -> bool:
        """変更が 1 件以上あるか."""
        return self.total_changes > 0


def compute_diff(
    desired: dict[str, str],
    current: dict[str, str],
) -> DiffResult:
    """desired state と current state の差分を計算する.

    Args:
        desired: desired state。キーはファイルパス、値はファイル内容。
        current: current state。キーはファイルパス、値はファイル内容。

    Returns:
        DiffResult: 追加・変更・削除に分類されたパスのリスト。
    """
    desired_paths = set(desired.keys())
    current_paths = set(current.keys())

    additions = sorted(desired_paths - current_paths)
    deletions = sorted(current_paths - desired_paths)
    modifications = sorted(p for p in desired_paths & current_paths if desired[p] != current[p])

    return DiffResult(
        additions=additions,
        modifications=modifications,
        deletions=deletions,
    )
