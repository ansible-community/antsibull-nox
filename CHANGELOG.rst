==================================
Antsibull Nox Helper Release Notes
==================================

.. contents:: Topics

v1.11.2
=======

Release Summary
---------------

Bugfix release.

Bugfixes
--------

- GitHub Action - use separate pin for Python 3.7 dependencies to ensure a virtualenv version is used that supports Python 3.7 (https://github.com/ansible-community/antsibull-nox/pull/322).
- GitHub Action - use separate pin for Python 3.9 dependencies to ensure a virtualenv version is used that supports Python 3.9 (https://github.com/ansible-community/antsibull-nox/pull/322).
- Replace internal extras with PEP735 dependency groups. This has no effect on users, unless you for some reason used one of these internal, undocumented extras (https://github.com/ansible-community/antsibull-nox/pull/319).

v1.11.1
=======

Release Summary
---------------

Bugfix release.

Bugfixes
--------

- Correctly sanitize session names when creating temporary directories (https://github.com/ansible-community/antsibull-nox/issues/313, https://github.com/ansible-community/antsibull-nox/pull/316).
- Fix bug in license check when trying to check file that no longer exists (https://github.com/ansible-community/antsibull-nox/issues/314, https://github.com/ansible-community/antsibull-nox/pull/315).

v1.11.0
=======

Release Summary
---------------

Feature and bugfix release.

Minor Changes
-------------

- The ``antsibull-nox release`` subcommand now requires antsibull-changelog 0.38.0 or newer (https://github.com/ansible-community/antsibull-nox/pull/309).
- The ``release vcs-preview`` subcommand now formats the changelog preview as plain text with ANSI formatting, limited to the number of columns of the terminal, instead of showing the RST sources which could require massive horizontal scrolling (https://github.com/ansible-community/antsibull-nox/pull/304).
- The antsibull-nox[releaser] group now requires antsibull-changelog 0.37.0+, which in turn requires antsibull-docutils[unicode] and thus a new transitive dependency for Python < 3.15 (https://github.com/ansible-community/antsibull-nox/pull/302, https://github.com/ansible-community/antsibull-nox/pull/304).

Bugfixes
--------

- Correctly handle symlinks to directories in the ``release validate`` subcommand, and other subcommands that validate release tarballs (https://github.com/ansible-community/antsibull-nox/pull/305).
- Fix previous version detection in ``release vcs-preview`` subcommand when there is no previous release in the current changelog, but a changelog ancestor is set (https://github.com/ansible-community/antsibull-nox/pull/300).
- Fix version warning output in ``release vcs-preview`` subcommand (https://github.com/ansible-community/antsibull-nox/pull/294).
- In ``antsibull-nox release vcs-preview``, do not use ANSI sequences or pager when the terminal is dumb (``TERM=dumb``) (https://github.com/ansible-community/antsibull-nox/pull/308).
- Only check for config file / collection root existence when validating (linting) the configuration, not when loading it. This prevents the releaser having trouble when loading a release's antsibull-nox config which references config files or directories that do not exist in the current branch (https://github.com/ansible-community/antsibull-nox/pull/296).
- When changelog operations fail due to ansible-doc failing, show nicer error messages (https://github.com/ansible-community/antsibull-nox/pull/293).
- When checking requirements for ``antsibull-nox release``, also check the requests version (https://github.com/ansible-community/antsibull-nox/pull/303).
- When rendering the changelog for use in the ``release release`` and ``release create-vcs-ui-release`` subcommands, use the changelog data file from the release tag and not from the current branch. The data file from the current branch might not include the release version the command needs to get the changelog entry for (https://github.com/ansible-community/antsibull-nox/pull/302).

v1.10.0
=======

Release Summary
---------------

Bugfix and feature release.

Minor Changes
-------------

- Add ``release`` subcommand to CLI tool that makes releasing certain Ansible collections easier. To install the extra requirements needed for this subcommand, use the dependency group ``releaser``: ``pip install antsibull-nox[releaser]``

  Right now, the releaser tooling included in antsibull-nox is experimental and might have breaking changes in regular minor feature releases
  (https://github.com/ansible-community/antsibull-nox/pull/272,
  https://github.com/ansible-community/antsibull-nox/pull/273,
  https://github.com/ansible-community/antsibull-nox/pull/278).

Bugfixes
--------

- Bump maximum used Python version to 3.15 (https://github.com/ansible-community/antsibull-nox/pull/281).
- Declare support for Python 3.15 (https://github.com/ansible-community/antsibull-nox/pull/276).
- For GitHub Actions, set ``gha-container`` to ``ubuntu-24.04`` if not set and Python < 3.10 is used (https://github.com/ansible-community/antsibull-nox/pull/281, https://github.com/ansible-community/antsibull-nox/pull/283).
- Update supported Python versions for ansible-core milestone (https://github.com/ansible-community/antsibull-nox/pull/274).

v1.9.3
======

Release Summary
---------------

Maintenance release.

Bugfixes
--------

- Adjust internal ansible-core metadata to the latest ``milestone`` branch bump (https://github.com/ansible-community/antsibull-nox/pull/264).

v1.9.2
======

Release Summary
---------------

Maintenance release.

Bugfixes
--------

- Ansible-core now has a ``stable-2.22`` branch, and ``devel``'s version has been bumped to 2.23 (https://github.com/ansible-community/antsibull-nox/pull/263).
- When invoking antsibull-docs, make sure that the ``GIT_CEILING_DIRECTORIES`` environment variable is updated so that VCS detection will not accidentally detect git for collections in antsibull-nox's collection cache (https://github.com/ansible-community/antsibull-nox/pull/262).

v1.9.1
======

Release Summary
---------------

Bugfix release.

Bugfixes
--------

- When removing files from a set of matches, for example for applying a separate linter configuration for modules, file extensions were handled incorrectly (https://github.com/ansible-community/antsibull-nox/pull/257).

v1.9.0
======

Release Summary
---------------

Feature and bugfix release.

Minor Changes
-------------

- Add a top-level ``version`` field to the config file format (https://github.com/ansible-community/antsibull-nox/pull/239).
- Allow to explicitly specify that antsibull-nox is not running in an CI environment by setting the ``CI`` environment variable to the string ``false`` (https://github.com/ansible-community/antsibull-nox/pull/245).
- Antsibull-nox now allows to write output on succeeded and failed sessions for consumption by `ansibullbot <https://github.com/ansible-community/collection_bot/>`__ and as JUnit XML files for consumption by other tools. All built-in sessions support this, with varying degrees of useful information in the reports (https://github.com/ansible-community/antsibull-nox/pull/225).
- Explicitly set permissions to minimum for GitHub Actions and shared workflows (https://github.com/ansible-community/antsibull-nox/pull/236).
- Improve ``mypy`` output parsing; now support end position (https://github.com/ansible-community/antsibull-nox/pull/243).
- Improve ``ruff check`` output parsing; use name if code is not supplied (https://github.com/ansible-community/antsibull-nox/pull/243).
- Improve bot output for ``formatter`` session, and general output for ``ruff check --fix`` in CI (https://github.com/ansible-community/antsibull-nox/pull/241).
- Improve the GitHub Action by avoiding unnecessary nested groups (https://github.com/ansible-community/antsibull-nox/pull/247).
- Make output parsing more strict and stable (https://github.com/ansible-community/antsibull-nox/pull/243).
- Pin dependencies for GitHub Action and several important nox sessions (https://github.com/ansible-community/antsibull-nox/issues/246, https://github.com/ansible-community/antsibull-nox/pull/249).
- Run all tests in built-in sessions ``extra-checks``, ``docs-check``, ``license-check``, ``formatters``, ``codeqa``, and ``yamllint``, even if earlier tests in the same session fail (https://github.com/ansible-community/antsibull-nox/issues/228, https://github.com/ansible-community/antsibull-nox/pull/229).
- The action and shared workflows now pin all GitHub Actions that are not under direct control of github.com/ansible-community (https://github.com/ansible-community/antsibull-nox/pull/236).
- The shared workflows now pin the action from this repository by using a `new GitHub Action reference syntax <https://github.blog/changelog/2026-07-30-reference-same-repository-actions-with-self-repository-syntax/>`__ (https://github.com/ansible-community/antsibull-nox/pull/237).
- Use new validation feature of pydantic dependency if available (https://github.com/ansible-community/antsibull-nox/pull/238).
- When using nox 2026.08.10 or newer, ansible-test sessions get a range of supported Python versions assigned instead of a single version that's determined from the supported versions and the found Python interpreters. This removes the confusing extra Python version from the session names, and avoids having to re-implement a Python interpreter discovery method similar to nox's (https://github.com/ansible-community/antsibull-nox/pull/232).

Bugfixes
--------

- Fix index error when marking errors at the end of a file (https://github.com/ansible-community/antsibull-nox/pull/240).

v1.8.1
======

Release Summary
---------------

Maintenance release.

Bugfixes
--------

- Add estimated Python versions for ansible-core 2.26 to 2.29, including the 'every 6th release' rule for target Python support (https://github.com/ansible-community/antsibull-nox/pull/223).
- Adjust internal ansible-core metadata to the latest ``milestone`` branch bump (https://github.com/ansible-community/antsibull-nox/pull/224).

v1.8.0
======

Release Summary
---------------

Bugfix and feature release.

Minor Changes
-------------

- Add ``antsibull-nox update-azp-config`` subcommand for updating an AZP configuration file to list all ansible-test nox sessions matching certain restrictions (https://github.com/ansible-community/antsibull-nox/pull/200, https://github.com/ansible-community/antsibull-nox/pull/206, https://github.com/ansible-community/antsibull-nox/pull/220).
- Allow to always copy the repository structure before invoking ``ansible-test env`` by setting the ``ANTSIBULL_NOX_ALWAYS_COPY_REPO_STRUCTURE`` environment variable to ``true``. This is mainly needed to work around a bug in ``ansible-test env`` in conjunction with AZP (https://github.com/ansible-community/antsibull-nox/pull/202).
- Allow to configure whether ``ansible-test integration`` is passed the ``--continue-on-error`` flag (https://github.com/ansible-community/antsibull-nox/pull/201).
- Allow to configure whether ``ansible-test integration`` is passed the ``--retry-on-error`` flag (https://github.com/ansible-community/antsibull-nox/pull/201).
- Allow to control ansible-test coverage analysis more throught the environment variables ``ANTSIBULL_NOX_COVERAGE_DESTINATION``, ``ANTSIBULL_NOX_COVERAGE_ANALYSIS_FILE``, and ``ANTSIBULL_NOX_COVERAGE_NO_XML`` (https://github.com/ansible-community/antsibull-nox/pull/205).
- Allow to control whether ansible-test integration tests should run tests marked as ``unstable`` if changes affect them throught the environment variable ``ANTSIBULL_NOX_INTEGRATION_ALLOW_UNSTABLE_CHANGED`` (https://github.com/ansible-community/antsibull-nox/pull/208).
- Allow to split up unit test sessions per Python version, and allow finer control which Python versions for every ansible-core version to control a unit test session for (https://github.com/ansible-community/antsibull-nox/pull/209).
- Expose ``antsibull_nox.IN_CI`` constant that can be used in nox sessions to determine whether the session runs in CI (https://github.com/ansible-community/antsibull-nox/pull/203).
- Expose ``nice_docker_names`` map in ``sessions.ansible_test_integration`` that allows to translate custom Docker container names into "nice", human-readable strings for use in display-name templating (https://github.com/ansible-community/antsibull-nox/pull/204).
- Expose ``nice_target_names`` map in ``sessions.ansible_test_integration`` that allows to translate ansible-test target names into "nice", human-readable strings for use in display-name templating (https://github.com/ansible-community/antsibull-nox/pull/204).
- In the GH action, allow to control whether ansible-test integration tests should run tests marked as ``unstable`` if changes affect them with the ``allow-unstable-changed`` option (https://github.com/ansible-community/antsibull-nox/pull/208).
- In the GHA shared workflow, integration tests now always run tests marked as ``unstable`` if changes affect them in pull requests (https://github.com/ansible-community/antsibull-nox/pull/208).
- Provide ``docker_nice`` and ``remote_nice`` names for use in display-name templating for ``sessions.ansible_test_integration`` (https://github.com/ansible-community/antsibull-nox/pull/204).
- Run ``ansible-test env`` before running ansible-test tests. Also allow to supply ``--timeout`` parameter by setting ``ANTSIBULL_NOX_TIMEOUT`` environment variable; this is for use in CI systems such as Azure Pipelines (https://github.com/ansible-community/antsibull-nox/pull/199).
- The shared GHA workflow can now be configured with ``allow-coverage-cd-override: true`` to also interpret ``ci_complete`` and ``ci_coverage`` in the last commit message of a PR or push, similar to the AZP CI scripts in ansible-core and several collections (https://github.com/ansible-community/antsibull-nox/pull/207).
- Update supported Python versions for ansible-core devel (https://github.com/ansible-community/antsibull-nox/pull/210).

Bugfixes
--------

- Fix accidentally completely skipping yamllint and extra checks during change detection (https://github.com/ansible-community/antsibull-nox/issues/212, https://github.com/ansible-community/antsibull-nox/issues/215, https://github.com/ansible-community/antsibull-nox/pull/218).
- Make CI detection also work in Azure Pipelines (https://github.com/ansible-community/antsibull-nox/pull/203).
- The GitHub action now restricts virtualenv to < 21.5.0 when Python 3.8 is used (for example to run Ansible 2.9 tests). virtualenv 21.5.0 no longer supports Python 3.8 (https://github.com/ansible-community/antsibull-nox/issues/216, https://github.com/ansible-community/antsibull-nox/pull/217).
- The license-check session now installs resuse per default as ``resuse[charset-normalizer]`` and not simply ``reuse``. This is necessary in Ansible's AZP environment (https://github.com/ansible-community/antsibull-nox/pull/219).

v1.7.0
======

Release Summary
---------------

Feature release.

Minor Changes
-------------

- A Molecule session can now be added with ``[sessions.molecule]`` in ``antsibull-nox.toml`` (https://github.com/ansible-community/antsibull-nox/issues/162, https://github.com/ansible-community/antsibull-nox/pull/187).
- Ansible-core devel now supports Python 3.15 (https://github.com/ansible-community/antsibull-nox/pull/198).
- Provide a decorator ``@antsibull_nox.sessions.install_packages()`` in the public API that allows to install Python packages for nox sessions in a way that can later be used to provide a unified way to pin packages and update package lockfiles (https://github.com/ansible-community/antsibull-nox/pull/194).

v1.6.0
======

Release Summary
---------------

Feature and bugfix release.

Minor Changes
-------------

- Allow to run commands before executing nox in shared workflows (https://github.com/ansible-community/antsibull-nox/pull/188).
- Always show tracebacks in case of errors for ansible-core 2.19+ in integration tests. Showing these has been turned off by default in ansible-core 2.19, which is great for intentional errors, but makes debugging unintentional ones (like plugin crashes) hard to debug since you do not see where the error comes from (https://github.com/ansible-community/antsibull-nox/pull/190).
- Antsibull-nox's ansible-core ``devel`` and ``milestone`` branch versions have been updated to 2.22. This means that ``stable-2.21`` will now be added to CI matrices if ``max_version`` has not been explicitly specified (https://github.com/ansible-community/antsibull-nox/pull/195).

Bugfixes
--------

- If change detection is enabled and ``antsibull-nox.toml`` or a linter's config file is changed, check all files (https://github.com/ansible-community/antsibull-nox/issues/183, https://github.com/ansible-community/antsibull-nox/pull/185).
- Run ``ruff check`` with ``--quiet`` to avoid warnings to prevent parsing of the JSON output (https://github.com/ansible-community/antsibull-nox/issues/184, https://github.com/ansible-community/antsibull-nox/pull/186).

v1.5.0
======

Release Summary
---------------

Bugfix and feature release.

Minor Changes
-------------

- Allow to configure which files and directories are modules and module utils (https://github.com/ansible-community/antsibull-nox/pull/181).
- Allow to define the Python code files that the linters should run on (https://github.com/ansible-community/antsibull-nox/issues/178, https://github.com/ansible-community/antsibull-nox/pull/181).
- Allow to set minimum Python version supported by a collection. This is currently used for the ``[sessions.ansible_test_integration_w_default_container]`` section (https://github.com/ansible-community/antsibull-nox/issues/163, https://github.com/ansible-community/antsibull-nox/pull/176).
- Allow to specify special configs for modules for all formatters and linters in the ``lint`` section (https://github.com/ansible-community/antsibull-nox/pull/181).
- Format messages nicely outside CI, or when not configured otherwise (https://github.com/ansible-community/antsibull-nox/pull/175).
- Improve error reporting system used by internal scripts (https://github.com/ansible-community/antsibull-nox/pull/171).
- Improve output parsing and formatting for pylint and mypy checks (https://github.com/ansible-community/antsibull-nox/pull/171).
- In the ``ruff check`` and ``ruff check --fix`` checks, make sure to run ruff in a ``ansible_collections/<namespace>/<name>/`` structure so that import classification works correctly. The output of these checks is now handled as JSON and parsed and then formatted by antsibull-nox (https://github.com/ansible-community/antsibull-nox/pull/171).
- When antsibull-docs 2.24.0+ is available, the ``docs-check`` session now uses its JSON message format (https://github.com/ansible-community/antsibull-nox/pull/173).

Bugfixes
--------

- Extra code files were ignored so far in the ``pylint`` test. They are now used there as well (https://github.com/ansible-community/antsibull-nox/pull/181).
- Fix ``antsibull-nox-config`` session in case antsibull-nox has not been installed in ``$PATH`` (https://github.com/ansible-community/antsibull-nox/pull/169).
- Fix reporting of locations when running yamllint for YAML code blocks in RST extra docs (https://github.com/ansible-community/antsibull-nox/pull/177).
- Only pass ``--color [yes]`` to ansible-test when nox is running in color mode (https://github.com/ansible-community/antsibull-nox/pull/174).
- Remove superfluous call from the ``antsibull-nox-config`` session (https://github.com/ansible-community/antsibull-nox/pull/172).

v1.4.1
======

Release Summary
---------------

Bugfix release.

Bugfixes
--------

- Avoid construct that does not work with Pythons before 3.13 (https://github.com/ansible-community/antsibull-nox/pull/165).
- Fix compatibility with Python 3.9, and for Python versions < 3.12 (https://github.com/ansible-community/antsibull-nox/pull/168).
- Make sure to set ``ANTSIBULL_NOX_IGNORE_INSTALLED_COLLECTIONS`` in the GitHub Action also while setting up the nox environment(s) (https://github.com/ansible-community/antsibull-nox/pull/166).

v1.4.0
======

Release Summary
---------------

New bugfix and feature release.

Minor Changes
-------------

- Add Python 3.15 to Python version search list (https://github.com/ansible-community/antsibull-nox/pull/142).
- Allow to specify extra ``requirements.yml`` files for ansible-lint (https://github.com/ansible-community/antsibull-nox/issues/156, https://github.com/ansible-community/antsibull-nox/issues/161).
- Also look for needed collections before running ansible-lint `in other places that ansible-lint searches for requirements.yml <https://github.com/ansible/ansible-lint/blob/main/src/ansiblelint/rules/syntax_check.md#syntax-checkunknown-module>`__ (https://github.com/ansible-community/antsibull-nox/issues/156, https://github.com/ansible-community/antsibull-nox/pull/159).
- Declare support for Python 3.14 (https://github.com/ansible-community/antsibull-nox/pull/141).
- Use Python 3.14 for antsibull-nox action (https://github.com/ansible-community/antsibull-nox/pull/141).
- When determining changed files for pylint and mypy, also consider files that (transitively) import the changed files (https://github.com/ansible-community/antsibull-nox/pull/143).
- When running ansible-galaxy to list, download, or install collections, look in the current session's venv first (https://github.com/ansible-community/antsibull-nox/pull/155, https://github.com/ansible-community/antsibull-nox/pull/157, https://github.com/ansible-community/antsibull-nox/pull/158, https://github.com/ansible-community/antsibull-nox/pull/160).

Bugfixes
--------

- Adjust URLs for antsibull-nox in new templated noxfiles (https://github.com/ansible-community/antsibull-nox/pull/148).
- Avoid using relative symlinks to link from temporary collection root to collections. This can cause problems with non-canonical paths (https://github.com/ansible-community/antsibull-nox/issues/152, https://github.com/ansible-community/antsibull-nox/pull/153).
- If pylint's output is not valid JSON, show output instead of crashing (https://github.com/ansible-community/antsibull-nox/pull/140).
- When computing Python 3 only paths for black or pylint, do not recurse into ``__pycache__`` (https://github.com/ansible-community/antsibull-nox/pull/143).
- When determining which files to run various Python linters on when change detection is enabled, ensure to restrict to Python files (https://github.com/ansible-community/antsibull-nox/pull/146).
- Work around `bug in ansible-galaxy when no collections are found <https://github.com/ansible/ansible/issues/73127>`__ (https://github.com/ansible-community/antsibull-nox/pull/154).

v1.3.2
======

Release Summary
---------------

Maintenance release.

Minor Changes
-------------

- Antsibull-nox's ansible-core ``devel`` and ``milestone`` branch versions have been updated to 2.21. This means that ``stable-2.20`` will now be added to CI matrices if ``max_version`` has not been explicitly specified (https://github.com/ansible-community/antsibull-nox/pull/139).

v1.3.1
======

Release Summary
---------------

Bugfix release.

Bugfixes
--------

- Fix ``mypy`` invocation in ``typing`` session. For some reason the file list always ended up empty and ``mypy`` got skipped (https://github.com/ansible-community/antsibull-nox/pull/137).
- isort invocation - make sure to pass ``--src`` in an appropriate directory structure to ensure correct and more consistent sorting (https://github.com/ansible-community/antsibull-nox/issues/134, https://github.com/ansible-community/antsibull-nox/pull/136).

v1.3.0
======

Release Summary
---------------

Feature and bugfix release.

Minor Changes
-------------

- Allow to add tags to integration test sessions, automatically add tags to all sessions showing up in the matrix, and allow filtering the CI matrix generated by the shared workflow by these tags (https://github.com/ansible-community/antsibull-nox/issues/125, https://github.com/ansible-community/antsibull-nox/pull/125, https://github.com/ansible-community/antsibull-nox/pull/126).
- Allow to specify Ansible variables in integration tests directly or through environment variables with new ``ansible_vars`` config directive (https://github.com/ansible-community/antsibull-nox/pull/117).
- Allow to specify a list of packages, requirement files, and constraint files for every ``_package`` key in the config (https://github.com/ansible-community/antsibull-nox/issues/108, https://github.com/ansible-community/antsibull-nox/pull/119).
- Allow to specify individual ansible-test integration sessions with the new ``[sessions.ansible_test_integration]`` config setting (https://github.com/ansible-community/antsibull-nox/issues/114, https://github.com/ansible-community/antsibull-nox/pull/118).
- Allow to specify minimum/maximum ansible-core version to ``matrix-generator`` session and shared workflow (https://github.com/ansible-community/antsibull-nox/issues/113, https://github.com/ansible-community/antsibull-nox/pull/115, https://github.com/ansible-community/antsibull-nox/pull/126).
- Antsibull-nox now supports VCS configuration and basic change detection.
  At the moment, the following tests support change detection:

  * All ansible-test tests configured through ``antsibull-nox.toml``;
  * All ansible-test tests configured through ``noxfile.py`` that explicitly allow change detection;
  * All ``lint`` sessions (``formatters``, ``codeqa``, ``yamllint``, ``typing``);
  * The ``extra-checks`` session and all its tests;
  * All tests but ``reuse`` from the ``license-check`` session;
  * The `docs-check` sessions are restricted to changed files (for code-block tests),
    or skipped if there are no appropriate changed files.

  Change detection can be enabled with the environment variable ``ANTSIBULL_CHANGE_DETECTION``.
  The base branch can explicitly set with the environment variable ``ANTSIBULL_BASE_BRANCH``
  (https://github.com/ansible-community/antsibull-nox/issues/112,
  https://github.com/ansible-community/antsibull-nox/pull/120,
  https://github.com/ansible-community/antsibull-nox/pull/122,
  https://github.com/ansible-community/antsibull-nox/pull/123,
  https://github.com/ansible-community/antsibull-nox/pull/124,
  https://github.com/ansible-community/antsibull-nox/pull/129,
  https://github.com/ansible-community/antsibull-nox/pull/130).
- In ``[sessions.lint]``, ``pylint_extra_deps`` and ``mypy_extra_deps`` can now use package type dictionaries like ``{type = "requirements", file = "requirements/mypy-extra-deps.txt"}`` (https://github.com/ansible-community/antsibull-nox/pull/133).
- Make codecov upload for the shared nox workflow more flexible by allowing to disable it for specific event types (https://github.com/ansible-community/antsibull-nox/pull/132).
- Provide a new shared workflow ``.github/workflows/reusable-nox-run`` that allows to run nox with change detection (https://github.com/ansible-community/antsibull-nox/pull/128).
- The GitHub antsibull-nox action and the shared workflow support change detection.
  To enable change detection for PRs, simply set the workflow parameter ``change-detection-in-prs``
  to ``true``
  (https://github.com/ansible-community/antsibull-nox/issues/112,
  https://github.com/ansible-community/antsibull-nox/pull/120,
  https://github.com/ansible-community/antsibull-nox/pull/121).
- antsibull-nox now depends on antsibull-fileutils >= 1.5.0
  (https://github.com/ansible-community/antsibull-nox/pull/122).

Deprecated Features
-------------------

- In ``[sessions.lint]``, shell splitting of strings in ``pylint_extra_deps`` and ``mypy_extra_deps`` is deprecated and will stop working in future releases. Use package type dictionaries instead (https://github.com/ansible-community/antsibull-nox/pull/133).
- In ``[sessions.lint]``, using strings that start with dashes (``-``) is deprecated and will stop working in future releases. Use appropriate package type dictionaries instead (https://github.com/ansible-community/antsibull-nox/pull/133).
- In all ``_package`` options, package names starting with dashes (``-``) are deprecated and will stop working in future releases. Use appropriate package type dictionaries instead (https://github.com/ansible-community/antsibull-nox/pull/133).

v1.2.0
======

Release Summary
---------------

Maintenance and feature release.

Minor Changes
-------------

- Allow to install packages editably and from requirement files (https://github.com/ansible-community/antsibull-nox/pull/106).

Bugfixes
--------

- The ``action-groups`` extra check failed if ``plugins/modules/`` does not exist (https://github.com/ansible-community/antsibull-nox/pull/104).
- Update supported Python versions for ansible-core milestone (https://github.com/ansible-community/antsibull-nox/pull/109).

v1.1.1
======

Release Summary
---------------

Maintenance release.

Bugfixes
--------

- Update supported Python versions for ansible-core devel (https://github.com/ansible-community/antsibull-nox/pull/102).

v1.1.0
======

Release Summary
---------------

Feature release.

Minor Changes
-------------

- Add an ``ee-check`` session that allows test builds of execution environments (https://github.com/ansible-community/antsibull-nox/issues/16, https://github.com/ansible-community/antsibull-nox/pull/69, https://github.com/ansible-community/antsibull-nox/pull/99, https://github.com/ansible-community/antsibull-nox/pull/100, https://github.com/ansible-community/antsibull-nox/pull/101).
- Allow to set preference for container engines with ``ANTSIBULL_NOX_CONTAINER_ENGINE`` environment variable (https://github.com/ansible-community/antsibull-nox/issues/98, https://github.com/ansible-community/antsibull-nox/pull/100).
- The YAML-in-RST checker for the ``yamllint`` session now also checks ``ansible-output-data`` and ``ansible-output-meta`` directives for antsibull-doc's ``ansible-output`` subcommand (https://github.com/ansible-community/antsibull-nox/pull/95, https://github.com/ansible-community/antsibull-nox/pull/96).
- When using the reusable GHA workflow, execution environment tests are automatically added to the matrix (https://github.com/ansible-community/antsibull-nox/issues/16, https://github.com/ansible-community/antsibull-nox/pull/99).
- antsibull-nox now depends on antsibull-fileutils >= 1.4.0 (https://github.com/ansible-community/antsibull-nox/pull/97).

v1.0.0
======

Release Summary
---------------

First stable release.

Minor Changes
-------------

- New extra check ``avoid-characters`` allows to flag characters / regular expressions. This can for example be used to avoid tabulator characters, but also more complex character sequences (https://github.com/ansible-community/antsibull-nox/issues/89, https://github.com/ansible-community/antsibull-nox/pull/94).

v0.7.0
======

Release Summary
---------------

Feature release.

Minor Changes
-------------

- Antsibull-nox's ansible-core ``devel`` and ``milestone`` branch versions have been updated to 2.20. This means that ``stable-2.19`` will now be added to CI matrices if ``max_version`` has not been explicitly specified (https://github.com/ansible-community/antsibull-nox/pull/91).
- The ``docs-check`` session now also passes the new ``--check-extra-docs-refs`` parameter to ``antsibull-docs lint-collection-docs`` for antsibull-docs >= 2.18.0 (https://github.com/ansible-community/antsibull-nox/pull/90).

v0.6.0
======

Release Summary
---------------

Bugfix and feature release.

Minor Changes
-------------

- Add new extra check ``no-trailing-whitespace`` (https://github.com/ansible-community/antsibull-nox/pull/85).
- Add new options to ``docs-check`` that allow to validate code blocks in collection extra docs (https://github.com/ansible-community/antsibull-nox/pull/88).
- Support running ``ruff check --fix --select ...`` in the ``formatters`` session by setting ``run_ruff_autofix=true`` in the config (https://github.com/ansible-community/antsibull-nox/issues/70, https://github.com/ansible-community/antsibull-nox/pull/82).
- Support running ``ruff check`` in the ``codeqa`` session by setting ``run_ruff_check=true`` in the config (https://github.com/ansible-community/antsibull-nox/issues/70, https://github.com/ansible-community/antsibull-nox/pull/82).
- Support running ``ruff format`` in the ``formatters`` session by setting ``run_ruff_format=true`` in the config (https://github.com/ansible-community/antsibull-nox/issues/70, https://github.com/ansible-community/antsibull-nox/pull/82).
- The ``yamllint`` test now also checks YAML and YAML+Jinja code blocks in extra documentation (``.rst`` files in ``docs/docsite/rst/``) (https://github.com/ansible-community/antsibull-nox/pull/87).

Bugfixes
--------

- Do not fail if an unexpected action group is found that only contains a metadata entry (https://github.com/ansible-community/antsibull-nox/pull/81).
- Fix config file types for ``no_unwanted_files_skip_directories`` and ``no_unwanted_files_yaml_directories`` to what is documented; that is, do not allow ``None`` (https://github.com/ansible-community/antsibull-nox/pull/85).
- Ignore metadata entries in action groups (https://github.com/ansible-community/antsibull-nox/pull/81).
- The ``no_unwanted_files_skip_directories`` option for the ``no-unwanted-files`` was not used (https://github.com/ansible-community/antsibull-nox/pull/85).

v0.5.0
======

Release Summary
---------------

Feature and bugfix release.

Minor Changes
-------------

- Allow to pass environment variables as Ansible variables for integration tests with the new ``ansible_vars_from_env_vars`` option for ``sessions.ansible_test_integration_w_default_container`` (https://github.com/ansible-community/antsibull-nox/pull/78).

Bugfixes
--------

- Fix action group test. No errors were reported due to a bug in the test (https://github.com/ansible-community/antsibull-nox/pull/80).

v0.4.0
======

Release Summary
---------------

Feature and bugfix release.

Major Changes
-------------

- Required collections can now be installed from different sources per depending on the ansible-core version (https://github.com/ansible-community/antsibull-nox/pull/76).

Minor Changes
-------------

- Capture mypy and pylint errors to report paths of files relative to collection's root, instead of relative to the virtual ``ansible_collections`` directory (https://github.com/ansible-community/antsibull-nox/pull/75).
- Make yamllint plugin check also check doc fragments (https://github.com/ansible-community/antsibull-nox/pull/73).
- Positional arguments passed to nox are now forwarded to ``ansible-lint`` (https://github.com/ansible-community/antsibull-nox/pull/74).
- The yamllint session now ignores ``RETURN`` documentation with values ``#`` and `` # `` (https://github.com/ansible-community/antsibull-nox/pull/71).
- The yamllint test no longer shows all filenames in the command line (https://github.com/ansible-community/antsibull-nox/pull/72).

Bugfixes
--------

- Adjust yamllint test to no longer use the user's global config, but only the project's config (https://github.com/ansible-community/antsibull-nox/pull/72).

v0.3.0
======

Release Summary
---------------

Feature release that is stabilizing the API.

All noxfiles and configs using this version should still work with antsibull-nox 1.0.0,
unless a critical problem is found that cannot be solved in any other way.

Minor Changes
-------------

- Add ``antsibull-nox init`` command that creates a ``noxfile.py`` and ``antsibull-nox.tomll`` to get started (https://github.com/ansible-community/antsibull-nox/pull/58).
- Add ``callback_before`` and ``callback_after`` parameters to ``antsibull_nox.add_ansible_test_session()`` (https://github.com/ansible-community/antsibull-nox/pull/63).
- Add a ``antsibull-nox`` CLI tool with a subcommand ``lint-config`` that lints ``noxfile.py`` and the ``antsibull-nox.toml`` config file (https://github.com/ansible-community/antsibull-nox/pull/56).
- Add a session for linting the antsibull-nox configuration to ``lint`` (https://github.com/ansible-community/antsibull-nox/pull/56).
- Add new options ``skip_tests``, ``allow_disabled``, and ``enable_optional_errors`` for ansible-test sanity sessions (https://github.com/ansible-community/antsibull-nox/pull/61).
- Allow to disable coverage upload for specific integration test jobs in shared workflow with ``has-coverage=false`` in extra data (https://github.com/ansible-community/antsibull-nox/pull/64).
- Ensure that Galaxy importer's output is actually collapsed on GHA (https://github.com/ansible-community/antsibull-nox/pull/67).
- Never show Galaxy importer output unless it can be collapsed, verbosity is enabled, or a new config option ``galaxy_importer_always_show_logs`` is set to ``true`` (https://github.com/ansible-community/antsibull-nox/pull/67).
- Skip symlinks that do not point to files in ``license-check`` and ``yamllint`` sessions (https://github.com/ansible-community/antsibull-nox/pull/61).
- Update shared workflow to use a ``display-name`` and ``gha-container`` extra data (https://github.com/ansible-community/antsibull-nox/pull/63).

Removed Features (previously deprecated)
----------------------------------------

- Removed all deprecated functions from ``antsibull_nox.**`` that generate sessions. The only functions left that are public API are ``antsibull_nox.load_antsibull_nox_toml()``, ``antsibull_nox.add_ansible_test_session()``, and ``antsibull_nox.sessions.prepare_collections()`` (https://github.com/ansible-community/antsibull-nox/pull/54).

Bugfixes
--------

- Action groups extra test no longer fails if ``action_groups`` does not exist in ``meta/runtime.yml``. It can now be used to ensure that there is no action group present in ``meta/runtime.yml`` (https://github.com/ansible-community/antsibull-nox/pull/60).
- Do not fail when trying to install an empty list of packages when ``run_reuse=false`` (https://github.com/ansible-community/antsibull-nox/pull/65).
- Make sure that ``extra_code_files`` is considered for ``black`` when ``run_black_modules=false`` (https://github.com/ansible-community/antsibull-nox/pull/59).
- Make sure to flush stdout after calling ``print()`` (https://github.com/ansible-community/antsibull-nox/pull/67).

v0.2.0
======

Release Summary
---------------

Major extension and overhaul with many breaking changes. The next minor release is expected to bring more stabilization.

Major Changes
-------------

- There is now a new function ``antsibull_nox.load_antsibull_nox_toml()`` which loads ``antsibull-nox.toml`` and creates configuration and sessions from it. Calling other functionality from ``antsibull_nox`` in ``noxfile.py`` is only necessary for creating own specialized sessions, or ansible-test sessions that cannot be created with the ``antsibull_nox.add_all_ansible_test_*_test_sessions*()`` type functions (https://github.com/ansible-community/antsibull-nox/pull/50, https://github.com/ansible-community/antsibull-nox/issues/34).

Minor Changes
-------------

- Add descriptions to generated sessions that are shown when running ``nox --list`` (https://github.com/ansible-community/antsibull-nox/pull/31).
- Add function ``add_matrix_generator`` which allows to generate matrixes for CI systems for ansible-test runs (https://github.com/ansible-community/antsibull-nox/pull/32).
- Add several new functions to add ansible-test runs (https://github.com/ansible-community/antsibull-nox/issues/5, https://github.com/ansible-community/antsibull-nox/pull/32, https://github.com/ansible-community/antsibull-nox/pull/41, https://github.com/ansible-community/antsibull-nox/pull/45).
- Add shared workflow for running ansible-test from nox and generating the CI matrix from nox as well (https://github.com/ansible-community/antsibull-nox/issues/35, https://github.com/ansible-community/antsibull-nox/pull/37, https://github.com/ansible-community/antsibull-nox/pull/38, https://github.com/ansible-community/antsibull-nox/pull/48, https://github.com/ansible-community/antsibull-nox/pull/53).
- Allow to add ``yamllint`` session to ``lint`` meta-session that checks YAML files, and YAML content embedded in plugins and sidecar docs (https://github.com/ansible-community/antsibull-nox/pull/42).
- Allow to add ansible-lint session (https://github.com/ansible-community/antsibull-nox/issues/40, https://github.com/ansible-community/antsibull-nox/pull/49).
- Allow to disable using installed collections that are not checked out next to the current one by setting the environment variable ``ANTSIBULL_NOX_IGNORE_INSTALLED_COLLECTIONS`` to ``true`` (https://github.com/ansible-community/antsibull-nox/pull/51).
- Collapse Galaxy importer's output in GitHub Actions (https://github.com/ansible-community/antsibull-nox/pull/46).
- In the GitHub Action, no longer use installed collections, but only ones that have been checked out next to the current one. This avoids using collections that come with the Ansible community package installed in the default GHA image (https://github.com/ansible-community/antsibull-nox/pull/51).
- The action allows to install additional Python versions with the new ``extra-python-versions`` option (https://github.com/ansible-community/antsibull-nox/pull/32).
- The action allows to pass extra commands after ``--`` with the new ``extra-args`` option (https://github.com/ansible-community/antsibull-nox/pull/32).
- antsibull-nox now automatically installs missing collections. It uses ``.nox/.cache`` to store the collection artifacts and the extracted collections (https://github.com/ansible-community/antsibull-nox/pull/46, https://github.com/ansible-community/antsibull-nox/pull/52, https://github.com/ansible-community/antsibull-nox/issues/7).
- pydantic is now a required Python dependency of antsibull-nox (https://github.com/ansible-community/antsibull-nox/pull/50).
- tomli is now a required Python dependency of antsibull-nox for Python versions 3.9 and 3.10 For Python 3.11+, the standard library tomllib will be used (https://github.com/ansible-community/antsibull-nox/pull/50).

Deprecated Features
-------------------

- All functions in ``antsibull_nox.**`` are deprecated except ``antsibull_nox.load_antsibull_nox_toml()``, ``antsibull_nox.add_ansible_test_session()``, and ``antsibull_nox.sessions.prepare_collections()``. The other function will still work for the next minor release, but will then be removed. Use ``antsibull-nox.toml`` and ``antsibull_nox.load_antsibull_nox_toml()`` instead (https://github.com/ansible-community/antsibull-nox/pull/50).

v0.1.0
======

Release Summary
---------------

Feature release.

Minor Changes
-------------

- A ``build-import-check`` session that builds and tries to import the collection with Galaxy Importer can be added with ``add_build_import_check()`` (https://github.com/ansible-community/antsibull-nox/issues/15, https://github.com/ansible-community/antsibull-nox/pull/17).
- A ``docs-check`` session that runs ``antsibull-docs lint-collection-docs`` can be added with ``add_docs_check()`` (https://github.com/ansible-community/antsibull-nox/issues/8, https://github.com/ansible-community/antsibull-nox/pull/14).
- A ``extra-checks`` session that runs extra checks such as ``no-unwanted-files`` or ``action-groups`` can be added with ``add_extra_checks()`` (https://github.com/ansible-community/antsibull-nox/issues/8, https://github.com/ansible-community/antsibull-nox/pull/14).
- A ``license-check`` session that runs ``reuse`` and checks for bad licenses can be added with ``add_license_check()`` (https://github.com/ansible-community/antsibull-nox/issues/8, https://github.com/ansible-community/antsibull-nox/pull/14).
- Allow to decide which sessions should be marked as default and which not (https://github.com/ansible-community/antsibull-nox/issues/18, https://github.com/ansible-community/antsibull-nox/pull/20).
- Allow to provide ``extra_code_files`` to ``add_lint_sessions()`` (https://github.com/ansible-community/antsibull-nox/pull/14).
- Check whether we're running in CI using the generic ``$CI`` enviornment variable instead of ``$GITHUB_ACTIONS``. ``$CI`` is set to ``true`` on Github Actions, Gitlab CI, and other CI systems (https://github.com/ansible-community/antsibull-nox/pull/28).
- For running pylint and mypy, copy the collection and dependent collections into a new tree. This allows the collection repository to be checked out outside an approriate tree structure, and it also allows the dependent collections to live in another tree structure, as long as ``ansible-galaxy collection list`` can find them (https://github.com/ansible-community/antsibull-nox/pull/1).
- When a collection checkout is not part of an ``ansible_collections`` tree, look for collections in adjacent directories of the form ``<namespace>.<name>`` that match the containing collection's FQCN (https://github.com/ansible-community/antsibull-nox/issues/6, https://github.com/ansible-community/antsibull-nox/pull/22).
- antsibull-nox now depends on antsibull-fileutils >= 1.2.0 (https://github.com/ansible-community/antsibull-nox/pull/1).

Breaking Changes / Porting Guide
--------------------------------

- The nox workflow now by default runs all sessions, unless restricted with the ``sessions`` parameter (https://github.com/ansible-community/antsibull-nox/pull/14).

Bugfixes
--------

- Make sure that black in CI checks formatting instead of just reformatting (https://github.com/ansible-community/antsibull-nox/pull/14).

v0.0.1
======

Release Summary
---------------

Initial alpha release.
