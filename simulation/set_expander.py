"""set_expander — set.yml の include (glob only) を展開してファイルパス一覧を返す.

仕様参照: docs/ssot-distribution-system-spec-final-2026-04-06.md § 15, § 16, § 17
制約:
  - include only / glob only / regex 禁止
  - 上から順に評価し、重複は後勝ち (dedupe)
  - 存在しない include パスはエラーにせず警告を返す
  - セット依存 (set:/dependencies:) は禁止
"""

from __future__ import annotations

import fnmatch
import logging
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class SetDefinition:
    """include only / glob only のセット定義."""

    include: list[str] = field(default_factory=list)


@dataclass
class ExpandResult:
    """セット展開の結果."""

    files: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _walk_files(base_dir: Path) -> Iterator[str]:
    """base_dir 以下のファイルを相対パスで列挙する."""
    for path in sorted(base_dir.rglob("*")):
        if path.is_file():
            yield path.relative_to(base_dir).as_posix()


def _match_glob(pattern: str, paths: list[str]) -> list[str]:
    """fnmatch でパス一覧に対して glob パターンを適用する.

    注意: `**` を含むパターンは再帰マッチとして扱う。
    """
    matched: list[str] = []
    for p in paths:
        if fnmatch.fnmatch(p, pattern):
            matched.append(p)
        elif "**" in pattern:
            # `a/**/b` 形式への対応: パターンを簡易展開して再試行する
            simplified = pattern.replace("**/", "*/").replace("/**", "/*")
            if fnmatch.fnmatch(p, simplified):
                matched.append(p)
    return matched


def expand_set(
    set_def: SetDefinition,
    catalog_dir: Path,
) -> ExpandResult:
    """include glob を展開し、catalog_dir 内のファイルパス一覧を返す.

    Args:
        set_def: セット定義 (include リスト)。
        catalog_dir: セットの include を解決する基準ディレクトリ。

    Returns:
        ExpandResult: マッチしたファイルパスと警告のリスト。
    """
    if not catalog_dir.is_dir():
        raise ValueError(f"catalog_dir が存在しません: {catalog_dir}")

    all_files = list(_walk_files(catalog_dir))
    result_map: dict[str, None] = {}
    warnings: list[str] = []

    for pattern in set_def.include:
        matched = _match_glob(pattern, all_files)
        if not matched:
            msg = f"include パターンに一致するファイルがありません: {pattern}"
            logger.warning(msg)
            warnings.append(msg)
        for f in matched:
            result_map[f] = None

    return ExpandResult(files=list(result_map.keys()), warnings=warnings)


def expand_distribution_root(distribution_root: Path) -> ExpandResult:
    """ssot-core 専用: distribution_root 配下を全展開する (§ 17).

    Args:
        distribution_root: 展開起点ディレクトリ (set.yml からの相対パスで解決済み)。

    Returns:
        ExpandResult: 配下の全ファイルパスと警告。
    """
    if not distribution_root.is_dir():
        msg = f"distribution_root が存在しません: {distribution_root}"
        logger.warning(msg)
        return ExpandResult(files=[], warnings=[msg])

    return ExpandResult(files=list(_walk_files(distribution_root)), warnings=[])
