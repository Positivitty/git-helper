"""Edge case tests for git_commands.py.

Ensures the app never crashes when given unexpected inputs or when
git operations fail. Every function should return (False, error_string)
on failure rather than raising an unhandled exception.
"""

import os
import shutil
import subprocess
import tempfile

import pytest

import git_commands


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def tmp_git_repo(tmp_path):
    """Create a temporary git repo with one commit."""
    repo = str(tmp_path / "test_repo")
    os.makedirs(repo)
    subprocess.run(["git", "init"], cwd=repo, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, capture_output=True)
    # Create an initial commit so HEAD exists
    filepath = os.path.join(repo, "README.md")
    with open(filepath, "w") as f:
        f.write("# Test\n")
    subprocess.run(["git", "add", "."], cwd=repo, capture_output=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=repo, capture_output=True)
    return repo


@pytest.fixture
def tmp_empty_repo(tmp_path):
    """Create a temporary git repo with NO commits."""
    repo = str(tmp_path / "empty_repo")
    os.makedirs(repo)
    subprocess.run(["git", "init"], cwd=repo, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, capture_output=True)
    return repo


@pytest.fixture
def non_git_dir(tmp_path):
    """Create a temporary directory that is NOT a git repo."""
    d = str(tmp_path / "not_a_repo")
    os.makedirs(d)
    return d


# ---------------------------------------------------------------------------
# A. git_commands with invalid / non-existent repo paths
# ---------------------------------------------------------------------------

class TestInvalidRepoPaths:
    """Every command should return (False, ...) for bad paths, never crash."""

    def test_status_nonexistent_path(self):
        success, output = git_commands.git_status("/tmp/does_not_exist_12345")
        assert success is False

    def test_add_nonexistent_path(self):
        success, output = git_commands.git_add("/tmp/does_not_exist_12345")
        assert success is False

    def test_commit_nonexistent_path(self):
        success, output = git_commands.git_commit("/tmp/does_not_exist_12345", "msg")
        assert success is False

    def test_push_nonexistent_path(self):
        success, output = git_commands.git_push("/tmp/does_not_exist_12345")
        assert success is False

    def test_pull_nonexistent_path(self):
        success, output = git_commands.git_pull("/tmp/does_not_exist_12345")
        assert success is False

    def test_branches_nonexistent_path(self):
        success, output = git_commands.git_branches("/tmp/does_not_exist_12345")
        assert success is False

    def test_current_branch_nonexistent_path(self):
        success, output = git_commands.git_current_branch("/tmp/does_not_exist_12345")
        assert success is False

    def test_checkout_nonexistent_path(self):
        success, output = git_commands.git_checkout("/tmp/does_not_exist_12345", "main")
        assert success is False

    def test_log_nonexistent_path(self):
        success, output = git_commands.git_log("/tmp/does_not_exist_12345")
        assert success is False

    def test_changed_files_nonexistent_path(self):
        files = git_commands.git_changed_files("/tmp/does_not_exist_12345")
        assert files == []

    def test_local_branches_nonexistent_path(self):
        branches = git_commands.git_local_branches("/tmp/does_not_exist_12345")
        assert branches == []


# ---------------------------------------------------------------------------
# B. Commands on a non-git directory
# ---------------------------------------------------------------------------

class TestNonGitDirectory:
    """Commands run on a plain directory should fail gracefully."""

    def test_status_non_git(self, non_git_dir):
        success, output = git_commands.git_status(non_git_dir)
        assert success is False
        assert "fatal" in output.lower() or "not a git repository" in output.lower()

    def test_add_non_git(self, non_git_dir):
        success, output = git_commands.git_add(non_git_dir)
        assert success is False

    def test_commit_non_git(self, non_git_dir):
        success, output = git_commands.git_commit(non_git_dir, "test message")
        assert success is False

    def test_current_branch_non_git(self, non_git_dir):
        success, output = git_commands.git_current_branch(non_git_dir)
        assert success is False

    def test_local_branches_non_git(self, non_git_dir):
        branches = git_commands.git_local_branches(non_git_dir)
        assert branches == []

    def test_changed_files_non_git(self, non_git_dir):
        files = git_commands.git_changed_files(non_git_dir)
        assert files == []


# ---------------------------------------------------------------------------
# C. Empty / None-like inputs
# ---------------------------------------------------------------------------

class TestEmptyInputs:
    """Functions should handle empty strings and edge-case inputs."""

    def test_commit_empty_message(self, tmp_git_repo):
        # Stage a change first
        with open(os.path.join(tmp_git_repo, "file.txt"), "w") as f:
            f.write("content")
        git_commands.git_add(tmp_git_repo)
        success, output = git_commands.git_commit(tmp_git_repo, "")
        assert success is False

    def test_checkout_empty_branch(self, tmp_git_repo):
        success, output = git_commands.git_checkout(tmp_git_repo, "")
        assert success is False

    def test_create_branch_empty_name(self, tmp_git_repo):
        success, output = git_commands.git_create_branch(tmp_git_repo, "")
        assert success is False

    def test_merge_empty_branch(self, tmp_git_repo):
        success, output = git_commands.git_merge(tmp_git_repo, "")
        assert success is False

    def test_clone_empty_url(self, tmp_path):
        dest = str(tmp_path / "clone_dest")
        success, output = git_commands.git_clone("", dest)
        assert success is False

    def test_add_files_empty_list(self, tmp_git_repo):
        success, output = git_commands.git_add_files(tmp_git_repo, [])
        assert success is False
        assert "No files to stage" in output


# ---------------------------------------------------------------------------
# D. Nonexistent branch operations
# ---------------------------------------------------------------------------

class TestNonexistentBranch:
    """Checkout/merge with a branch that doesn't exist."""

    def test_checkout_nonexistent_branch(self, tmp_git_repo):
        success, output = git_commands.git_checkout(tmp_git_repo, "branch-does-not-exist")
        assert success is False

    def test_merge_nonexistent_branch(self, tmp_git_repo):
        success, output = git_commands.git_merge(tmp_git_repo, "branch-does-not-exist")
        assert success is False


# ---------------------------------------------------------------------------
# E. Clone edge cases
# ---------------------------------------------------------------------------

class TestCloneEdgeCases:

    def test_clone_invalid_url(self, tmp_path):
        dest = str(tmp_path / "bad_clone")
        success, output = git_commands.git_clone("https://not-a-real-url.invalid/repo.git", dest)
        assert success is False

    def test_clone_into_existing_directory(self, tmp_git_repo, tmp_path):
        # Clone into a path that already exists
        success, output = git_commands.git_clone("https://github.com/octocat/Hello-World.git", tmp_git_repo)
        assert success is False


# ---------------------------------------------------------------------------
# F. State edge cases
# ---------------------------------------------------------------------------

class TestStateEdgeCases:

    def test_commit_on_clean_repo(self, tmp_git_repo):
        """Commit with nothing staged should fail gracefully."""
        success, output = git_commands.git_commit(tmp_git_repo, "empty commit attempt")
        assert success is False

    def test_push_no_remote(self, tmp_git_repo):
        """Push with no remote configured should fail gracefully."""
        success, output = git_commands.git_push(tmp_git_repo)
        assert success is False

    def test_pull_no_remote(self, tmp_git_repo):
        """Pull with no remote configured should fail gracefully."""
        success, output = git_commands.git_pull(tmp_git_repo)
        assert success is False

    def test_status_empty_repo(self, tmp_empty_repo):
        """Status on a repo with no commits."""
        success, output = git_commands.git_status(tmp_empty_repo)
        # git status works even on empty repos (shows "No commits yet")
        assert isinstance(success, bool)
        assert isinstance(output, str)

    def test_log_empty_repo(self, tmp_empty_repo):
        """Log on a repo with no commits should fail gracefully."""
        success, output = git_commands.git_log(tmp_empty_repo)
        assert success is False

    def test_log_detailed_empty_repo(self, tmp_empty_repo):
        """Detailed log on a repo with no commits should fail gracefully."""
        success, output = git_commands.git_log_detailed(tmp_empty_repo)
        assert success is False

    def test_undo_only_commit(self, tmp_git_repo):
        """Undo when there's only one commit (HEAD~1 on initial commit)."""
        # Call run_git_command directly (git_reset_soft lives on its own branch)
        success, output = git_commands.run_git_command(
            ["reset", "--soft", "HEAD~1"], cwd=tmp_git_repo
        )
        # This should fail because there's no parent commit
        assert success is False

    def test_add_when_nothing_changed(self, tmp_git_repo):
        """git add on a clean working tree should still succeed."""
        success, output = git_commands.git_add(tmp_git_repo)
        # git add . on clean tree returns 0 (success, just nothing to add)
        assert success is True


# ---------------------------------------------------------------------------
# G. Special characters in inputs
# ---------------------------------------------------------------------------

class TestSpecialCharacters:

    def test_branch_name_with_spaces(self, tmp_git_repo):
        """Branch names with spaces are invalid in git."""
        success, output = git_commands.git_create_branch(tmp_git_repo, "branch with spaces")
        assert success is False

    def test_branch_name_with_dots(self, tmp_git_repo):
        """Branch names with dots are valid."""
        success, output = git_commands.git_create_branch(tmp_git_repo, "feature.test")
        assert success is True

    def test_branch_name_with_slashes(self, tmp_git_repo):
        """Branch names with slashes are valid (e.g., feature/test)."""
        success, output = git_commands.git_create_branch(tmp_git_repo, "feature/test-branch")
        assert success is True

    def test_commit_message_with_quotes(self, tmp_git_repo):
        """Commit messages with quotes should work."""
        with open(os.path.join(tmp_git_repo, "file.txt"), "w") as f:
            f.write("content")
        git_commands.git_add(tmp_git_repo)
        success, output = git_commands.git_commit(tmp_git_repo, 'Fix "bug" in the app')
        assert success is True

    def test_commit_message_with_newlines(self, tmp_git_repo):
        """Commit messages with newlines should work."""
        with open(os.path.join(tmp_git_repo, "file.txt"), "w") as f:
            f.write("content")
        git_commands.git_add(tmp_git_repo)
        success, output = git_commands.git_commit(tmp_git_repo, "Line 1\nLine 2\nLine 3")
        assert success is True

    def test_very_long_commit_message(self, tmp_git_repo):
        """Very long commit messages should still work."""
        with open(os.path.join(tmp_git_repo, "file.txt"), "w") as f:
            f.write("content")
        git_commands.git_add(tmp_git_repo)
        long_msg = "A" * 5000
        success, output = git_commands.git_commit(tmp_git_repo, long_msg)
        assert success is True

    def test_unicode_commit_message(self, tmp_git_repo):
        """Unicode in commit messages should work."""
        with open(os.path.join(tmp_git_repo, "file.txt"), "w") as f:
            f.write("content")
        git_commands.git_add(tmp_git_repo)
        success, output = git_commands.git_commit(tmp_git_repo, "Fixed bug with emoji support")
        assert success is True


# ---------------------------------------------------------------------------
# H. Repo path with spaces
# ---------------------------------------------------------------------------

class TestPathWithSpaces:

    def test_status_path_with_spaces(self, tmp_path):
        """Repo paths containing spaces should work."""
        repo = str(tmp_path / "my project folder")
        os.makedirs(repo)
        subprocess.run(["git", "init"], cwd=repo, capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@t.com"], cwd=repo, capture_output=True)
        subprocess.run(["git", "config", "user.name", "T"], cwd=repo, capture_output=True)
        with open(os.path.join(repo, "README.md"), "w") as f:
            f.write("# Test\n")
        subprocess.run(["git", "add", "."], cwd=repo, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=repo, capture_output=True)

        success, output = git_commands.git_status(repo)
        assert success is True

    def test_commit_path_with_spaces(self, tmp_path):
        """Commit in a repo whose path has spaces."""
        repo = str(tmp_path / "my project")
        os.makedirs(repo)
        subprocess.run(["git", "init"], cwd=repo, capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@t.com"], cwd=repo, capture_output=True)
        subprocess.run(["git", "config", "user.name", "T"], cwd=repo, capture_output=True)
        with open(os.path.join(repo, "file.txt"), "w") as f:
            f.write("hello")
        subprocess.run(["git", "add", "."], cwd=repo, capture_output=True)

        success, output = git_commands.git_commit(repo, "initial")
        assert success is True


# ---------------------------------------------------------------------------
# I. run_git_command / run_gh_command robustness
# ---------------------------------------------------------------------------

class TestRunCommandRobustness:

    def test_run_git_command_returns_tuple(self):
        """run_git_command always returns a (bool, str) tuple."""
        result = git_commands.run_git_command(["status"], cwd="/tmp/does_not_exist_12345")
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], str)

    def test_run_git_command_invalid_subcommand(self, tmp_git_repo):
        """An invalid git subcommand should return (False, ...), not crash."""
        success, output = git_commands.run_git_command(["not-a-real-command"], cwd=tmp_git_repo)
        assert success is False

    def test_run_gh_command_returns_tuple(self):
        """run_gh_command always returns a (bool, str) tuple."""
        result = git_commands.run_gh_command(["not-a-real-command"])
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], str)
