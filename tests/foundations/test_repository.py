"""Verify documentation links follow the new project's repository identity."""

from scripts.repository import github_identity


def test_environment_identity_takes_precedence() -> None:
    """A template copy must link to its new CI repository."""
    assert (
        github_identity("new-owner/new-project", "git@github.com:old/source.git")
        == "new-owner/new-project"
    )


def test_git_https_and_ssh_origins_are_supported() -> None:
    """Local builds derive identity from common GitHub remote formats."""
    for origin in [
        "https://github.com/team/project.git",
        "git@github.com:team/project.git",
        "ssh://git@github.com/team/project.git",
    ]:
        assert github_identity(None, origin) == "team/project"


def test_absent_or_non_github_identity_omits_controls() -> None:
    """No source links are preferable to a misleading template fallback."""
    for origin in [
        "",
        "https://gitlab.com/team/project",
        "https://github.com/owner/repo/tree/main",
    ]:
        assert github_identity(None, origin) is None
