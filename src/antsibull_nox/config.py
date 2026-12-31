# Author: Felix Fontein <felix@fontein.de>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or
# https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2025, Ansible Project

"""
Config file schema.
"""

from __future__ import annotations

import os
import typing as t
from pathlib import Path

import pydantic as p

from antsibull_nox.ee_config import create_ee_config

from ._pydantic import (
    PYDANTIC_VERSION,
    forbid_extras,
    get_formatted_error_messages,
    register_files_and_dirs_to_validate,
    validate_files_and_dirs,
)
from .ansible import AnsibleCoreVersion, MinPythonVersionConstants
from .data.antsibull_nox_data_util import Message
from .sessions.utils.packages import PackageConstraints as _PackageConstraints
from .sessions.utils.packages import PackageEditable as _PackageEditable
from .sessions.utils.packages import PackageName as _PackageName
from .sessions.utils.packages import PackageRequirements as _PackageRequirements
from .sessions.utils.values import AnsibleValueExplicit as _AnsibleValueExplicit
from .sessions.utils.values import AnsibleValueFromEnv as _AnsibleValueFromEnv
from .utils import Version

try:
    from tomllib import load as _load_toml
    from tomllib import loads as _load_toml_data
except ImportError:
    from tomli import load as _load_toml  # type: ignore
    from tomli import loads as _load_toml_data  # type: ignore


CONFIG_FILENAME = "antsibull-nox.toml"


def _parse_version(value: t.Any) -> Version:
    if isinstance(value, Version):
        return value
    if isinstance(value, str) and "." in value:
        return Version.parse(value)
    raise ValueError("Must be version string")


def _parse_ansible_core_version(value: t.Any) -> AnsibleCoreVersion:
    if isinstance(value, Version):
        return value
    if isinstance(value, str):
        if value == "devel":
            return "devel"
        if value == "milestone":
            return "milestone"
        if "." in value:
            return Version.parse(value)
    raise ValueError("Must be ansible-core version string")


def _validate_collection_name(value: str) -> str:
    parts = value.split(".")
    if len(parts) != 2:
        raise ValueError("Collection name must be of the form '<namespace>.<name>'")
    if not parts[0].isidentifier():
        raise ValueError("Collection namespace must be Python identifier")
    if not parts[1].isidentifier():
        raise ValueError("Collection name must be Python identifier")
    return value


CollectionName = t.Annotated[str, p.AfterValidator(_validate_collection_name)]
PVersion = t.Annotated[Version, p.BeforeValidator(_parse_version)]
PAnsibleCoreVersion = t.Annotated[
    AnsibleCoreVersion, p.BeforeValidator(_parse_ansible_core_version)
]


class PackageName(p.BaseModel):
    """
    A PyPI package name.
    """

    type: t.Literal["package"] = "package"
    name: str

    def to_utils_instance(self) -> _PackageName:
        """
        Convert config object to runtime package name object.
        """
        return _PackageName(name=self.name)


class PackageEditable(p.BaseModel):
    """
    A PyPI package name that should be installed editably (if allowed).
    """

    type: t.Literal["editable"] = "editable"
    name: str

    def to_utils_instance(self) -> _PackageEditable:
        """
        Convert config object to runtime editable package name object.
        """
        return _PackageEditable(name=self.name)


class PackageRequirements(p.BaseModel):
    """
    A Python requirements.txt file.
    """

    type: t.Literal["requirements"] = "requirements"
    file: str

    def to_utils_instance(self) -> _PackageRequirements:
        """
        Convert config object to runtime package requirements object.
        """
        return _PackageRequirements(file=self.file)


class PackageConstraints(p.BaseModel):
    """
    A Python constraints.txt file.
    """

    type: t.Literal["constraints"] = "constraints"
    file: str

    def to_utils_instance(self) -> _PackageConstraints:
        """
        Convert config object to runtime package requirements object.
        """
        return _PackageConstraints(file=self.file)


PackageType = t.Union[
    PackageName,
    PackageEditable,
    PackageRequirements,
    PackageConstraints,
]


_VALID_PACKAGE_TYPE_NAMES = tuple(
    p.model_fields["type"].default for p in t.get_args(PackageType)
)

NeverAlwaysInCI = t.Literal["never", "always", "in-ci"]


def _package_name_validator(value: t.Any, *, keep_strings: bool = False) -> t.Any:
    """
    Convert plain strings into PackageName instances.
    """
    if isinstance(value, str):
        if keep_strings:
            return value
        return PackageName(name=value)
    if isinstance(value, dict):
        # Special-casing for "type" to provide a clean error message
        if "type" not in value or value["type"] not in _VALID_PACKAGE_TYPE_NAMES:
            raise ValueError(
                "Must provide a valid 'type' when specifying a package."
                + f" Valid types are: {', '.join(_VALID_PACKAGE_TYPE_NAMES)}"
            )
    return value


PackageField = t.Annotated[
    PackageType,
    p.Field(discriminator="type"),
    p.BeforeValidator(_package_name_validator),
]


def _package_string_discriminator(value: t.Any) -> t.Literal["package_type", "string"]:
    """
    Discriminate between a string and a package type.
    """
    if isinstance(value, str):
        return "string"
    return "package_type"


PackageFieldOrString = t.Annotated[
    t.Union[
        t.Annotated[PackageField, p.Tag("package_type")],
        t.Annotated[str, p.Tag("string")],
    ],
    p.Field(discriminator=p.Discriminator(_package_string_discriminator)),
    p.BeforeValidator(lambda value: _package_name_validator(value, keep_strings=True)),
]


def _packages_discriminator(value: t.Any) -> t.Literal["list", "single"]:
    """
    Discriminate between a list of package types and a single package type.
    """
    if isinstance(value, list):
        return "list"
    return "single"


Packages = t.Annotated[
    t.Union[
        t.Annotated[PackageField, p.Tag("single")],
        t.Annotated[list[PackageField], p.Tag("list")],
    ],
    p.Field(discriminator=p.Discriminator(_packages_discriminator)),
]


class _BaseModel(p.BaseModel):
    model_config = p.ConfigDict(frozen=True, extra="allow", validate_default=True)


@register_files_and_dirs_to_validate(
    existing_file_properties=(
        "ruff_config",
        "ruff_modules_config",
        "isort_config",
        "isort_modules_config",
        "black_config",
        "black_modules_config",
        "ruff_format_config",
        "ruff_format_modules_config",
        "ruff_autofix_config",
        "ruff_autofix_modules_config",
        "ruff_check_config",
        "ruff_check_modules_config",
        "flake8_config",
        "flake8_modules_config",
        "pylint_rcfile",
        "pylint_modules_rcfile",
        "yamllint_config",
        "yamllint_config_plugins",
        "yamllint_config_plugins_examples",
        "yamllint_config_extra_docs",
        "mypy_config",
        "mypy_modules_config",
    )
)
class SessionLint(_BaseModel):
    """
    Lint session config.
    """

    default: bool = True
    code_files: t.Union[t.Literal["default"], list[str]] = "default"
    extra_code_files: t.Optional[list[str]] = None
    module_files: t.Union[t.Literal["default"], list[str]] = "default"
    ruff_config: t.Optional[Path] = None
    ruff_modules_config: t.Optional[Path] = None
    ruff_package: Packages = PackageName(name="ruff")

    # isort:
    run_isort: bool = True
    isort_config: t.Optional[Path] = None
    isort_modules_config: t.Optional[Path] = None
    isort_package: Packages = PackageName(name="isort")

    # black:
    run_black: bool = True
    run_black_modules: t.Optional[bool] = None
    black_config: t.Optional[Path] = None
    black_modules_config: t.Optional[Path] = None
    black_package: Packages = PackageName(name="black")

    # ruff format:
    run_ruff_format: bool = False
    ruff_format_config: t.Optional[Path] = None
    ruff_format_modules_config: t.Optional[Path] = None
    ruff_format_package: t.Optional[Packages] = None

    # ruff autofix:
    run_ruff_autofix: bool = False
    ruff_autofix_config: t.Optional[Path] = None
    ruff_autofix_modules_config: t.Optional[Path] = None
    ruff_autofix_package: t.Optional[Packages] = None
    ruff_autofix_select: list[str] = []

    # ruff check:
    run_ruff_check: bool = False
    ruff_check_config: t.Optional[Path] = None
    ruff_check_modules_config: t.Optional[Path] = None
    ruff_check_package: t.Optional[Packages] = None

    # flake8:
    run_flake8: bool = True
    flake8_config: t.Optional[Path] = None
    flake8_modules_config: t.Optional[Path] = None
    flake8_package: Packages = PackageName(name="flake8")

    # pylint:
    run_pylint: bool = True
    pylint_rcfile: t.Optional[Path] = None
    pylint_modules_rcfile: t.Optional[Path] = None
    pylint_package: Packages = PackageName(name="pylint")
    pylint_ansible_core_package: Packages = PackageName(name="ansible-core")
    pylint_extra_deps: list[PackageFieldOrString] = []

    # yamllint:
    run_yamllint: bool = True
    yamllint_config: t.Optional[Path] = None
    yamllint_config_plugins: t.Optional[Path] = None
    yamllint_config_plugins_examples: t.Optional[Path] = None
    yamllint_config_extra_docs: t.Optional[Path] = None
    yamllint_package: Packages = PackageName(name="yamllint")
    yamllint_antsibull_docutils_package: Packages = PackageName(
        name="antsibull-docutils"
    )

    # mypy:
    run_mypy: bool = True
    mypy_config: t.Optional[Path] = None
    mypy_modules_config: t.Optional[Path] = None
    mypy_package: Packages = PackageName(name="mypy")
    mypy_ansible_core_package: Packages = PackageName(name="ansible-core")
    mypy_extra_deps: list[PackageFieldOrString] = []
    mypy_exclude_files: list[str] = []

    # antsibull-nox config lint:
    run_antsibullnox_config_lint: bool = True


class SessionDocsCheck(_BaseModel):
    """
    Docs check session config.
    """

    default: bool = True

    antsibull_docs_package: Packages = PackageName(name="antsibull-docs")
    ansible_core_package: Packages = PackageName(name="ansible-core")
    validate_collection_refs: t.Optional[t.Literal["self", "dependent", "all"]] = None
    extra_collections: list[CollectionName] = []

    codeblocks_restrict_types: t.Optional[list[str]] = None
    codeblocks_restrict_type_exact_case: bool = True
    codeblocks_allow_without_type: bool = True
    codeblocks_allow_literal_blocks: bool = True
    antsibull_docutils_package: Packages = PackageName(name="antsibull-docutils")


class SessionLicenseCheck(_BaseModel):
    """
    License check session config.
    """

    default: bool = True

    run_reuse: bool = True
    reuse_package: Packages = PackageName(name="reuse[charset-normalizer]")
    run_license_check: bool = True
    license_check_extra_ignore_paths: list[str] = []


class ExecutionEnvironmentConfig(_BaseModel):
    """
    Execution enviroment check session config.
    """

    name: str
    description: t.Optional[str] = None

    # EE definition
    version: t.Literal[3] = 3
    base_image_name: t.Optional[str] = None  # implicit default
    ansible_core_source: t.Literal["package_pip", "package_system"] = "package_pip"
    ansible_core_package: t.Optional[str] = None
    ansible_runner_source: t.Literal["package_pip", "package_system"] = "package_pip"
    ansible_runner_package: t.Optional[str] = None
    system_packages: list[str] = []
    python_packages: list[str] = []
    python_interpreter_package: t.Optional[str] = None
    python_path: t.Optional[str] = None
    config: dict[str, t.Any] = {}

    # EE tests
    test_playbooks: list[str]
    runtime_environment: dict[str, str] = {}
    runtime_container_options: list[str] = []
    runtime_extra_vars: dict[str, str] = {}

    def to_execution_environment_config(self) -> dict[str, t.Any]:
        """
        Convert TOML config to execution environment YAML.
        """

        dependencies: dict[str, t.Any] = {}
        if self.ansible_core_package is not None:
            dependencies["ansible_core"] = {
                self.ansible_core_source: self.ansible_core_package
            }
        if self.ansible_runner_package is not None:
            dependencies["ansible_runner"] = {
                self.ansible_runner_source: self.ansible_runner_package
            }
        if self.python_interpreter_package is not None:
            python_interpreter: dict[str, t.Any] = {
                "package_system": self.python_interpreter_package
            }
            if self.python_path is not None:
                python_interpreter["python_path"] = self.python_path
            dependencies["python_interpreter"] = python_interpreter
        if self.system_packages:
            dependencies["system"] = self.system_packages
        if self.python_packages:
            dependencies["python"] = self.python_packages

        simple_config = create_ee_config(
            version=self.version,
            base_image=(
                "registry.fedoraproject.org/fedora-toolbox:latest"
                if self.base_image_name is None
                else self.base_image_name
            ),
            base_image_is_default=self.base_image_name is None,
            dependencies=dependencies,
            config=self.config,
        )

        ee_config = {**simple_config, **self.config}

        return ee_config


class SessionExecutionEnvironmentCheck(_BaseModel):
    """
    Execution environment check session.
    """

    default: bool = False
    ansible_builder_package: Packages = PackageName(name="ansible-builder")
    ansible_core_package: t.Optional[Packages] = None
    ansible_navigator_package: Packages = PackageName(name="ansible-navigator")

    execution_environments: list[ExecutionEnvironmentConfig]


class ActionGroup(_BaseModel):
    """
    Information about an action group.
    """

    # Name of the action group.
    name: str
    # Regex pattern to match modules that could belong to this action group.
    pattern: str
    # Doc fragment that members of the action group must have, but no other module
    # must have
    doc_fragment: str
    # Exclusion list of modules that match the regex, but should not be part of the
    # action group. All other modules matching the regex are assumed to be part of
    # the action group.
    exclusions: list[str] = []


class AvoidCharacterGroup(_BaseModel):
    """
    Information about characters/regexes to avoid in files.
    """

    # User-friendly name
    name: t.Optional[str] = None

    # Regular expression
    regex: str

    # Extensions, paths, and directories to look for.
    # If None (not specified), will consider all files.
    match_extensions: t.Optional[list[str]] = None
    match_paths: t.Optional[list[str]] = None
    match_directories: t.Optional[list[str]] = None

    # Extensions, paths, and directories to skip.
    skip_extensions: list[str] = []
    skip_paths: list[str] = []
    skip_directories: list[str] = []


class SessionExtraChecks(_BaseModel):
    """
    Extra checks session config.
    """

    default: bool = True

    # no-unwanted-files:
    run_no_unwanted_files: bool = True
    no_unwanted_files_module_extensions: list[str] = [".cs", ".ps1", ".psm1", ".py"]
    no_unwanted_files_other_extensions: list[str] = [".py", ".pyi"]
    no_unwanted_files_yaml_extensions: list[str] = [".yml", ".yaml"]
    no_unwanted_files_skip_paths: list[str] = []
    no_unwanted_files_skip_directories: list[str] = []
    no_unwanted_files_yaml_directories: list[str] = [
        "plugins/test/",
        "plugins/filter/",
    ]
    no_unwanted_files_allow_symlinks: bool = False

    # action-groups:
    run_action_groups: bool = False
    action_groups_config: list[ActionGroup] = []

    # no-trailing-whitespace:
    run_no_trailing_whitespace: bool = False
    no_trailing_whitespace_skip_paths: list[str] = []
    no_trailing_whitespace_skip_directories: list[str] = []

    # avoid-characters:
    run_avoid_characters: bool = False
    avoid_character_group: list[AvoidCharacterGroup] = []


@register_files_and_dirs_to_validate(
    existing_file_properties=("galaxy_importer_config_path",)
)
class SessionBuildImportCheck(_BaseModel):
    """
    Collection build and Galaxy import session config.
    """

    default: bool = True

    ansible_core_package: Packages = PackageName(name="ansible-core")
    run_galaxy_importer: bool = True
    galaxy_importer_package: Packages = PackageName(name="galaxy-importer")
    # https://github.com/ansible/galaxy-importer#configuration
    galaxy_importer_config_path: t.Optional[Path] = None
    galaxy_importer_always_show_logs: bool = False


class DevelLikeBranch(_BaseModel):
    """
    A Git repository + branch for a devel-like branch of ansible-core.
    """

    repository: t.Optional[str] = None
    branch: str

    @p.model_validator(mode="before")
    @classmethod
    def _pre_validate(cls, values: t.Any) -> t.Any:
        if isinstance(values, str):
            return {"branch": values}
        if (
            isinstance(values, list)
            and len(values) == 2
            and all(isinstance(v, str) for v in values)
        ):
            return {"repository": values[0], "branch": values[1]}
        return values


class SessionAnsibleTestSanity(_BaseModel):
    """
    Ansible-test sanity tests session config.
    """

    default: bool = False

    include_devel: bool = False
    include_milestone: bool = False
    add_devel_like_branches: list[DevelLikeBranch] = []
    min_version: t.Optional[PVersion] = None
    max_version: t.Optional[PVersion] = None
    except_versions: list[PAnsibleCoreVersion] = []
    skip_tests: list[str] = []
    allow_disabled: bool = False
    enable_optional_errors: bool = False


class SessionAnsibleTestUnits(_BaseModel):
    """
    Ansible-test unit tests session config.
    """

    default: bool = False

    include_devel: bool = False
    include_milestone: bool = False
    add_devel_like_branches: list[DevelLikeBranch] = []
    min_version: t.Optional[PVersion] = None
    max_version: t.Optional[PVersion] = None
    except_versions: list[PAnsibleCoreVersion] = []
    split_by_python_version: bool = False
    core_python_versions: dict[t.Union[PAnsibleCoreVersion, str], list[PVersion]] = {}
    controller_python_versions_only: bool = False

    @p.model_validator(mode="after")
    def _validate_split_by_python_version(self) -> t.Self:
        if not self.split_by_python_version:
            if self.core_python_versions:
                raise ValueError(
                    "You cannot use core_python_versions if split_by_python_version=false"
                )
            if self.controller_python_versions_only:
                raise ValueError(
                    "You cannot set controller_python_versions_only=true"
                    " if split_by_python_version=false"
                )
        return self


class AnsibleValueExplicit(p.BaseModel):
    """
    An explicit value.
    """

    type: t.Literal["value"] = "value"
    value: t.Any

    template_value: t.Optional[str] = None

    def to_utils_instance(self) -> _AnsibleValueExplicit:
        """
        Convert config object to runtime Ansible value object.
        """
        return _AnsibleValueExplicit(
            value=self.value,
            template_value=self.template_value,
        )


class AnsibleValueFromEnv(p.BaseModel):
    """
    A value taken from an environment variable
    """

    type: t.Literal["env"] = "env"
    name: str
    fallback: t.Any = None
    unset_if_not_set: bool = False

    template_value: t.Optional[str] = None

    def to_utils_instance(self) -> _AnsibleValueFromEnv:
        """
        Convert config object to runtime Ansible value object.
        """
        return _AnsibleValueFromEnv(
            name=self.name,
            fallback=self.fallback,
            unset_if_not_set=self.unset_if_not_set,
            template_value=self.template_value,
        )


AnsibleValue = t.Union[
    AnsibleValueExplicit,
    AnsibleValueFromEnv,
]


_VALID_ANSIBLE_VALUE_TYPE_NAMES = tuple(
    p.model_fields["type"].default for p in t.get_args(AnsibleValue)
)


def ansible_value_validator(value: t.Any) -> t.Any:
    """
    Convert non-dicts into AnsibleValueExplicit instances.
    """
    if isinstance(value, (str, int, float, bool)):
        return AnsibleValueExplicit(value=value)
    if isinstance(value, dict):
        # Special-casing for "type" to provide a clean error message
        if "type" not in value or value["type"] not in _VALID_ANSIBLE_VALUE_TYPE_NAMES:
            raise ValueError(
                "Must provide a valid 'type' when specifying a value."
                + f" Valid types are: {', '.join(_VALID_ANSIBLE_VALUE_TYPE_NAMES)}"
            )
    return value


AnsibleValueField = t.Annotated[
    AnsibleValue,
    p.Field(discriminator="type"),
    p.BeforeValidator(ansible_value_validator),
]


class SessionAnsibleTestIntegrationWDefaultContainer(_BaseModel):
    """
    Ansible-test integration tests with default container session config.
    """

    default: bool = False

    include_devel: bool = False
    include_milestone: bool = False
    add_devel_like_branches: list[DevelLikeBranch] = []
    min_version: t.Optional[PVersion] = None
    max_version: t.Optional[PVersion] = None
    except_versions: list[PAnsibleCoreVersion] = []
    core_python_versions: dict[t.Union[PAnsibleCoreVersion, str], list[PVersion]] = {}
    controller_python_versions_only: bool = False
    ansible_vars_from_env_vars: dict[str, str] = {}
    ansible_vars: dict[str, AnsibleValueField] = {}
    retry_on_error: NeverAlwaysInCI = "never"
    continue_on_error: NeverAlwaysInCI = "never"

    @p.model_validator(mode="after")
    def _validate_core_keys(self) -> t.Self:
        branch_names = [dlb.branch for dlb in self.add_devel_like_branches]
        for key in self.core_python_versions:
            if isinstance(key, Version) or key in {"devel", "milestone"}:
                continue
            if key in branch_names:
                continue
            raise ValueError(
                f"Unknown ansible-core version or branch name {key!r} in core_python_versions"
            )
        return self


class SessionAnsibleTestIntegrationSession(_BaseModel):
    """
    Explicit ansible-test integration test session(s).
    """

    # The following fields allow one or more value; if multiple values are
    # specified, one session is created for every combination of values
    ansible_core: t.Union[PAnsibleCoreVersion, list[PAnsibleCoreVersion]]
    docker: t.Union[str, list[str], None] = None
    remote: t.Union[str, list[str], None] = None
    python_version: t.Union[PVersion, list[PVersion], None] = None
    target: t.Union[str, list[str], None] = None
    gha_container: t.Union[str, list[str], None] = None

    # Can only be used if ansible_core == "devel"
    devel_like_branch: t.Union[DevelLikeBranch, None] = None

    ansible_vars: dict[str, AnsibleValueField] = {}
    session_name_template: t.Union[str, None] = None
    display_name_template: t.Union[str, None] = None
    description_template: t.Union[str, None] = None

    retry_on_error: t.Optional[NeverAlwaysInCI] = None
    continue_on_error: t.Optional[NeverAlwaysInCI] = None

    # Tags for session registration; can be used by matrix generator
    tags: list[str] = []

    @p.model_validator(mode="after")
    def _validate_after(self) -> t.Self:
        has_docker = self.docker is not None
        has_remote = self.remote is not None
        if has_docker == has_remote:
            raise ValueError("Exactly one of remote and docker must be specified")

        if self.devel_like_branch is not None and self.ansible_core != ["devel"]:
            raise ValueError(
                "devel_like_branch can only be used if ansible_core is set to 'devel'"
            )
        return self


class SessionAnsibleTestIntegrationGroup(_BaseModel):
    """
    Group of explicit ansible-test integration tests.
    """

    session_name: t.Union[str, None] = None
    description: t.Union[str, None] = None

    docker: t.Union[str, list[str], None] = None
    remote: t.Union[str, list[str], None] = None
    python_version: t.Union[PVersion, list[PVersion], None] = None
    target: t.Union[str, list[str], None] = None
    gha_container: t.Union[str, list[str], None] = None

    ansible_vars: dict[str, AnsibleValueField] = {}
    sessions: list[SessionAnsibleTestIntegrationSession] = []

    session_name_template: t.Union[str, None] = None
    display_name_template: t.Union[str, None] = None
    description_template: t.Union[str, None] = None

    retry_on_error: t.Optional[NeverAlwaysInCI] = None
    continue_on_error: t.Optional[NeverAlwaysInCI] = None

    # Tags for session registration; can be used by matrix generator
    tags: list[str] = []


class SessionAnsibleTestIntegration(_BaseModel):
    """
    Explicit ansible-test integration tests.
    """

    default: bool = False

    ansible_vars: dict[str, AnsibleValueField] = {}
    sessions: list[SessionAnsibleTestIntegrationSession] = []
    groups: list[SessionAnsibleTestIntegrationGroup] = []

    retry_on_error: NeverAlwaysInCI = "never"
    continue_on_error: NeverAlwaysInCI = "never"

    session_name_template: str = (
        "ansible-test-integration-{target_dash}{ansible_core}"
        "{dash_docker_short}{dash_remote}{dash_python_version}"
    )
    display_name_template: str = (
        "Ⓐ{ansible_core}{plus_py_python_version}{plus_docker_short}{plus_remote}"
    )
    description_template: str = (
        "Run integration tests with ansible-core {ansible_core}, {docker_short}{remote}"
    )

    nice_target_names: dict[str, str] = {}
    nice_docker_names: dict[str, str] = {}

    # Tags for session registration; can be used by matrix generator
    tags: list[str] = []


class SessionAnsibleLint(_BaseModel):
    """
    Ansible-lint session config.
    """

    default: bool = True

    ansible_lint_package: Packages = PackageName(name="ansible-lint")
    additional_requirements_files: list[str] = []
    strict: bool = False


class SessionMolecule(_BaseModel):
    """
    Molecule session config.
    """

    default: bool = False

    molecule_package: Packages = PackageName(name="molecule")
    additional_requirements_files: list[str] = []
    debug: bool = False
    scenarios: t.Union[list[str], t.Literal["all"], None] = None
    parallel: bool = False
    report: bool = False
    command_borders: bool = False
    shared_state: bool = False


class Sessions(_BaseModel):
    """
    Configuration of nox sessions to add.
    """

    lint: t.Optional[SessionLint] = None
    docs_check: t.Optional[SessionDocsCheck] = None
    license_check: t.Optional[SessionLicenseCheck] = None
    extra_checks: t.Optional[SessionExtraChecks] = None
    build_import_check: t.Optional[SessionBuildImportCheck] = None
    ansible_test_sanity: t.Optional[SessionAnsibleTestSanity] = None
    ansible_test_units: t.Optional[SessionAnsibleTestUnits] = None
    ansible_test_integration_w_default_container: t.Optional[
        SessionAnsibleTestIntegrationWDefaultContainer
    ] = None
    ansible_test_integration: t.Optional[SessionAnsibleTestIntegration] = None
    ansible_lint: t.Optional[SessionAnsibleLint] = None
    molecule: t.Optional[SessionMolecule] = None
    ee_check: t.Optional[SessionExecutionEnvironmentCheck] = None


class CollectionSource(_BaseModel):
    """
    Source from which to install a collection.
    """

    source: str

    @p.model_validator(mode="before")
    @classmethod
    def _pre_validate(cls, values):
        if isinstance(values, str):
            return {"source": values}
        return values


class VCS(_BaseModel):
    """
    Version Control System configuration.
    """

    vcs: t.Literal["git"]
    development_branch: str
    # Wildcards are allowed in the lists:
    # (https://docs.python.org/3/library/fnmatch.html)
    stable_branches: list[str] = []


class CollectionConfig(_BaseModel):
    """
    Global collection configuration that isn't part of any other configuration.
    """

    min_python_version: t.Union[MinPythonVersionConstants, PVersion] = "default"


VersionBump = t.Literal["next-major", "next-minor", "next-bugfix", "post-prerelease"]
VersionBumpValues: tuple[VersionBump, ...] = t.get_args(VersionBump)


@register_files_and_dirs_to_validate(
    existing_directory_properties=("git_collection_root",)
)
class _GitReleaserFragment:
    git_release_branch: str = "main"
    git_collection_root: Path = Path(".")
    git_tag_format: str = "{version}"
    git_sign_commits: bool = True
    git_sign_tags: bool = True
    git_release_commit_message: str = "Release {version}."
    git_release_tag_message: str = "{version}"
    git_prepare_commit_message: str = "Prepare {version}."
    git_sign_other_commits: t.Optional[bool] = None
    git_post_release_bump: t.Optional[VersionBump] = None
    git_post_release_commit_message: t.Optional[str] = None


class _GitHubReleaserFragment(_GitReleaserFragment):
    github_org: str
    github_repo: str
    github_upstream_remote: str = "upstream"
    github_release_title: str
    github_release_body: str


class _GalaxyReadReleaserFragment:
    galaxy_base_url: str = "https://galaxy.ansible.com/api/"


class ZuulGitHubReleaser(
    _BaseModel, _GitHubReleaserFragment, _GalaxyReadReleaserFragment
):
    """
    Configuration for releasing with Zuul and GitHub.
    """

    type: t.Literal["zuul+github"]

    zuul_base_url: str
    zuul_tenant: str
    zuul_project_name: str


Releaser = t.Annotated[t.Union[ZuulGitHubReleaser], p.Field(discriminator="type")]


class Config(_BaseModel):
    """
    The contents of a antsibull-nox config file.
    """

    # For now the version is optional, and if not specified defaults to 1.
    version: t.Literal[1] = 1

    collection_sources: dict[CollectionName, CollectionSource] = {}
    collection_sources_per_ansible: dict[
        PAnsibleCoreVersion, dict[CollectionName, CollectionSource]
    ] = {}
    vcs: t.Optional[VCS] = None
    sessions: Sessions = Sessions()
    collection: CollectionConfig = CollectionConfig()
    releaser: t.Optional[Releaser] = None


def load_config_from_toml(path: str | os.PathLike) -> Config:
    """
    Load a config TOML file.
    """
    with open(path, "rb") as f:
        try:
            data = _load_toml(f)
        except ValueError as exc:
            raise ValueError(f"Error while reading {path}: {exc}") from exc
    return Config.model_validate(data)


def load_config_from_toml_data(*, path: str | os.PathLike, content: bytes) -> Config:
    """
    Load a config TOML file from a file's data.
    """
    try:
        data = _load_toml_data(content.decode("utf-8", errors="strict"))
    except UnicodeError as exc:
        raise ValueError(f"Error while decoding {path}: {exc}") from exc
    except ValueError as exc:
        raise ValueError(f"Error while reading {path}: {exc}") from exc
    return Config.model_validate(data)


def lint_config_toml_messages() -> list[Message]:
    """
    Lint config files
    """
    path = CONFIG_FILENAME
    errors = []

    try:
        with open(path, "rb") as f:
            data = _load_toml(f)

        # https://github.com/pydantic/pydantic/discussions/2652#discussioncomment-17853656
        if PYDANTIC_VERSION < (2, 12):
            forbid_extras(Config)
            config = Config.model_validate(data)
        else:
            config = Config.model_validate(data, extra="forbid")

        missing_files_dirs = []
        if config.sessions.lint:
            missing_files_dirs.extend(
                validate_files_and_dirs(
                    config.sessions.lint, model=SessionLint, path=["sessions", "lint"]
                )
            )
        if config.sessions.build_import_check:
            missing_files_dirs.extend(
                validate_files_and_dirs(
                    config.sessions.build_import_check,
                    model=SessionBuildImportCheck,
                    path=["sessions", "build_import_check"],
                )
            )
        if isinstance(config.releaser, _GitReleaserFragment):
            missing_files_dirs.extend(
                validate_files_and_dirs(
                    config.releaser, model=_GitReleaserFragment, path=["releaser"]
                )
            )
        for entry in missing_files_dirs:
            errors.append(
                Message(
                    file=path,
                    start=None,
                    end=None,
                    level="error",
                    id=None,
                    message=entry,
                )
            )
    except p.ValidationError as exc:
        for error in get_formatted_error_messages(exc):
            errors.append(
                Message(
                    file=path,
                    start=None,
                    end=None,
                    level="error",
                    id=None,
                    message=f"{error}",
                )
            )
    except ValueError as exc:
        errors.append(
            Message(
                file=path,
                start=None,
                end=None,
                level="error",
                id=None,
                message=f"{exc}",
            )
        )
    except FileNotFoundError:
        errors.append(
            Message(
                file=path,
                start=None,  # pylint: disable=R0801
                end=None,
                level="error",
                id=None,
                message="File does not exist",
            )
        )
    except IOError as exc:
        errors.append(
            Message(
                file=path,
                start=None,
                end=None,
                level="error",
                id=None,
                message=f"{exc}",
            )
        )
    return errors


def lint_config_toml() -> list[str]:
    """
    Lint config files
    """
    return [
        f"{message.file}: {message.message}" for message in lint_config_toml_messages()
    ]


def create_config_not_found_error() -> FileNotFoundError:
    """
    Create a FileNotFoundError for the config file.
    """
    return FileNotFoundError(f"No such file or directory: {CONFIG_FILENAME!r}")
