# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or
# https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026, Ansible Project

# pylint: disable=missing-function-docstring

"""
Test lint sessions.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock, patch

from antsibull_nox.config import CollectionConfig, SessionLint, Sessions
from antsibull_nox.interpret_config import _add_sessions
from antsibull_nox.paths.match import FileCollector
from antsibull_nox.python.python_dependencies import PythonDependencyInfo
from antsibull_nox.sessions.lint import _get_files, add_lint_sessions, add_typing

from ..utils import chdir


def _setup_collection_tree(tmp_path: Path) -> None:
    files = [
        "plugins/modules/mod_a.py",
        "plugins/modules/mod_excluded.py",
        "plugins/plugin_utils/util_a.py",
        "tests/unit/test_a.py",
        "tests/integration/targets/django_manage/files/probe.py",
    ]
    for rel in files:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# test\n", encoding="utf-8")


def test_session_lint_mypy_exclude_files_config() -> None:
    default_cfg = SessionLint()
    assert default_cfg.mypy_exclude_files == []

    custom_cfg = SessionLint(
        mypy_exclude_files=["tests/integration/targets/django_*/files/*"]
    )
    assert custom_cfg.mypy_exclude_files == [
        "tests/integration/targets/django_*/files/*"
    ]


def test_get_files_exclude_with_change_detection(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(
            ["tests/integration/targets/django_*/files/*"], glob=True
        )
        changed = [
            Path("plugins/plugin_utils/util_a.py"),
            Path("tests/integration/targets/django_manage/files/probe.py"),
        ]
        with patch(
            "antsibull_nox.sessions.utils.paths.get_changes", return_value=changed
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=False,
                config=None,
                config_modules=None,
            )
        assert files == [Path("plugins/plugin_utils/util_a.py")]
        assert files_modules is None
        assert files_other is None


def test_get_files_all_changed_files_excluded(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(
            ["tests/integration/targets/django_*/files/*"], glob=True
        )
        changed = [Path("tests/integration/targets/django_manage/files/probe.py")]
        with patch(
            "antsibull_nox.sessions.utils.paths.get_changes", return_value=changed
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=False,
                config=None,
                config_modules=None,
            )
        assert files == []
        assert files_modules is None
        assert files_other is None


def test_get_files_exclude_full_run(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(
            ["tests/integration/targets/django_*/files/*"], glob=True
        )
        with patch("antsibull_nox.sessions.utils.paths.get_changes", return_value=None):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=False,
                config=None,
                config_modules=None,
            )
        assert files is not None
        assert sorted(files) == [Path("plugins"), Path("tests/unit")]
        assert files_modules is None
        assert files_other is None


def test_get_files_exclude_split_modules(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(
            [
                "plugins/modules/mod_excluded.py",
                "tests/integration/targets/django_*/files/*",
            ],
            glob=True,
        )
        changed = [
            Path("plugins/modules/mod_a.py"),
            Path("plugins/modules/mod_excluded.py"),
            Path("plugins/plugin_utils/util_a.py"),
            Path("tests/integration/targets/django_manage/files/probe.py"),
        ]
        with patch(
            "antsibull_nox.sessions.utils.paths.get_changes", return_value=changed
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=True,
                config=None,
                config_modules=None,
            )
        assert files is None
        assert files_modules == [Path("plugins/modules/mod_a.py")]
        assert files_other == [Path("plugins/plugin_utils/util_a.py")]
        assert module_files.get_paths() == [Path("plugins/modules")]


def test_get_files_split_modules_without_exclude(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        changed = [
            Path("plugins/modules/mod_a.py"),
            Path("plugins/plugin_utils/util_a.py"),
        ]
        with patch(
            "antsibull_nox.sessions.utils.paths.get_changes", return_value=changed
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=None,
                split_modules=True,
                config=None,
                config_modules=None,
            )
        assert files is None
        assert files_modules == [Path("plugins/modules/mod_a.py")]
        assert files_other == [Path("plugins/plugin_utils/util_a.py")]


def test_get_files_exclude_split_modules_full_run_and_list_paths(
    tmp_path: Path,
) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = [Path("plugins"), Path("tests")]
        module_files = [Path("plugins/modules")]
        exclude_files = [
            Path("plugins/modules/mod_excluded.py"),
            Path("tests/integration/targets/django_manage/files/probe.py"),
        ]
        with patch("antsibull_nox.sessions.utils.paths.get_changes", return_value=None):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=True,
                config=None,
                config_modules=None,
            )
        assert files is None
        assert files_modules == [Path("plugins/modules/mod_a.py")]
        assert files_other is not None
        assert sorted(files_other) == [
            Path("plugins/plugin_utils"),
            Path("tests/unit"),
        ]
        assert module_files == [Path("plugins/modules")]


def test_get_files_exclude_empty_glob(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(["nonexistent/*"], glob=True)
        changed = [Path("plugins/plugin_utils/util_a.py")]
        with patch(
            "antsibull_nox.sessions.utils.paths.get_changes", return_value=changed
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=False,
                config=None,
                config_modules=None,
            )
        assert files == [Path("plugins/plugin_utils/util_a.py")]
        assert files_modules is None
        assert files_other is None


def test_get_files_exclude_with_python_deps(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        cwd = Path.cwd()
        util_a = cwd / "plugins/plugin_utils/util_a.py"
        probe = cwd / "tests/integration/targets/django_manage/files/probe.py"
        dep_info = PythonDependencyInfo(
            file_to_module_path={},
            module_path_to_file={},
            file_to_imported_modules={},
            file_to_imported_by_modules={
                util_a: (frozenset(), frozenset([probe])),
            },
        )
        code_files = FileCollector.create(["plugins", "tests"], glob=True)
        module_files = FileCollector.create(["plugins/modules"], glob=True)
        exclude_files = FileCollector.create(
            ["tests/integration/targets/django_*/files/*"], glob=True
        )
        with (
            patch(
                "antsibull_nox.sessions.utils.paths.get_changes",
                return_value=[Path("plugins/plugin_utils/util_a.py")],
            ),
            patch(
                "antsibull_nox.sessions.utils.paths.get_python_dependency_info",
                return_value=dep_info,
            ),
        ):
            files, files_modules, files_other = _get_files(
                code_files=code_files,
                module_files=module_files,
                exclude_files=exclude_files,
                split_modules=False,
                cd_add_python_deps="importing-changed",
                config=None,
                config_modules=None,
            )
        assert files == [Path("plugins/plugin_utils/util_a.py")]
        assert files_modules is None
        assert files_other is None


def test_interpret_config_passes_mypy_exclude_files(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        cconfig = CollectionConfig()

        sessions_with_exclude = Sessions(
            lint=SessionLint(
                mypy_exclude_files=["tests/integration/targets/django_*/files/*"],
            )
        )
        with (
            patch("antsibull_nox.interpret_config.add_lint_sessions") as mock_add_lint,
            patch("antsibull_nox.interpret_config.add_matrix_generator"),
        ):
            _add_sessions(sessions_with_exclude, cconfig)
        mock_add_lint.assert_called_once()
        mypy_exclude = mock_add_lint.call_args.kwargs["mypy_exclude_files"]
        assert isinstance(mypy_exclude, FileCollector)
        assert mypy_exclude.get_paths() == [
            Path("tests/integration/targets/django_manage/files/probe.py")
        ]

        sessions_empty = Sessions(lint=SessionLint())
        with (
            patch("antsibull_nox.interpret_config.add_lint_sessions") as mock_add_lint,
            patch("antsibull_nox.interpret_config.add_matrix_generator"),
        ):
            _add_sessions(sessions_empty, cconfig)
        mock_add_lint.assert_called_once()
        assert mock_add_lint.call_args.kwargs["mypy_exclude_files"] is None


def test_add_lint_sessions_forwards_mypy_exclude_files() -> None:
    exclude_files = [Path("tests/integration/targets/django_manage/files/probe.py")]
    with (
        patch("antsibull_nox.sessions.lint.add_lint"),
        patch("antsibull_nox.sessions.lint.add_formatters"),
        patch("antsibull_nox.sessions.lint.add_codeqa"),
        patch("antsibull_nox.sessions.lint.add_config_lint"),
        patch("antsibull_nox.sessions.lint.add_typing") as mock_add_typing,
    ):
        add_lint_sessions(
            run_mypy=True,
            mypy_exclude_files=exclude_files,
        )
    mock_add_typing.assert_called_once()
    assert mock_add_typing.call_args.kwargs["mypy_exclude_files"] == exclude_files


def test_add_typing_forwards_mypy_exclude_files_to_get_files() -> None:
    exclude_files = [Path("tests/integration/targets/django_manage/files/probe.py")]
    registered: list[Callable[..., None]] = []

    def fake_nox_session(
        **_kwargs: object,
    ) -> Callable[[Callable[..., None]], Callable[..., None]]:
        def decorator(func: Callable[..., None]) -> Callable[..., None]:
            registered.append(func)
            return func

        return decorator

    with (
        patch("antsibull_nox.sessions.lint.nox.session", side_effect=fake_nox_session),
        patch(
            "antsibull_nox.sessions.lint.install_packages",
            side_effect=lambda **_kw: (lambda fn: fn),
        ),
    ):
        add_typing(
            code_files=[Path("plugins")],
            module_files=[Path("plugins/modules")],
            run_mypy=True,
            mypy_config=None,
            mypy_modules_config=None,
            mypy_package="mypy",
            mypy_ansible_core_package=None,
            mypy_extra_deps=[],
            mypy_exclude_files=exclude_files,
        )

    assert len(registered) == 1
    mock_session = MagicMock()
    mock_prepared = MagicMock()
    mock_prepared.prefix_current_paths.return_value = []
    with (
        patch("antsibull_nox.sessions.lint.get_session_reporter"),
        patch(
            "antsibull_nox.sessions.lint.prepare_collections",
            return_value=mock_prepared,
        ),
        patch(
            "antsibull_nox.sessions.lint._get_files", return_value=([], None, None)
        ) as mock_get_files,
        patch("antsibull_nox.sessions.lint.print_messages"),
    ):
        registered[0](mock_session)

    mock_get_files.assert_called_once()
    assert mock_get_files.call_args.kwargs["exclude_files"] == exclude_files


def test_get_files_empty_exclude_collector_preserves_dot(tmp_path: Path) -> None:
    _setup_collection_tree(tmp_path)
    with chdir(tmp_path):
        exclude = FileCollector.create(["nonexistent/*"], glob=True)
        with patch("antsibull_nox.sessions.utils.paths.get_changes", return_value=None):
            files, files_modules, files_other = _get_files(
                code_files=[Path(".")],
                module_files=[Path("plugins/modules")],
                exclude_files=exclude,
                split_modules=False,
                config=None,
                config_modules=None,
            )
    assert files == [Path(".")]
    assert files_modules is None
    assert files_other is None
