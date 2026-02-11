"""Git command wrapper functions using subprocess."""

import subprocess
from typing import List, Tuple, Optional


def run_git_command(args: List[str], cwd: Optional[str] = None) -> Tuple[bool, str]:
    """Run a git command and return (success, output)."""
    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        output = result.stdout + result.stderr
        return result.returncode == 0, output.strip()
    except Exception as e:
        return False, str(e)


def git_clone(url: str, path: str) -> Tuple[bool, str]:
    """Clone a repository from URL to path."""
    return run_git_command(["clone", url, path])


def git_status(repo_path: str) -> Tuple[bool, str]:
    """Get the status of the repository."""
    return run_git_command(["status"], cwd=repo_path)


def git_add(repo_path: str, files: str = ".") -> Tuple[bool, str]:
    """Stage files for commit."""
    return run_git_command(["add", files], cwd=repo_path)


def git_commit(repo_path: str, message: str) -> Tuple[bool, str]:
    """Commit staged changes with a message."""
    return run_git_command(["commit", "-m", message], cwd=repo_path)


def git_push(repo_path: str) -> Tuple[bool, str]:
    """Push commits to remote."""
    return run_git_command(["push"], cwd=repo_path)


def git_pull(repo_path: str) -> Tuple[bool, str]:
    """Pull from remote."""
    return run_git_command(["pull"], cwd=repo_path)


def git_branches(repo_path: str) -> Tuple[bool, str]:
    """List all branches."""
    return run_git_command(["branch", "-a"], cwd=repo_path)


def git_current_branch(repo_path: str) -> Tuple[bool, str]:
    """Get the current branch name."""
    return run_git_command(["branch", "--show-current"], cwd=repo_path)


def git_checkout(repo_path: str, branch: str) -> Tuple[bool, str]:
    """Switch to a branch."""
    return run_git_command(["checkout", branch], cwd=repo_path)


def git_create_branch(repo_path: str, name: str) -> Tuple[bool, str]:
    """Create and switch to a new branch."""
    return run_git_command(["checkout", "-b", name], cwd=repo_path)


def git_merge(repo_path: str, branch: str) -> Tuple[bool, str]:
    """Merge a branch into the current branch."""
    return run_git_command(["merge", branch], cwd=repo_path)


def git_local_branches(repo_path: str) -> List[str]:
    """Get list of local branch names."""
    success, output = run_git_command(["branch", "--format=%(refname:short)"], cwd=repo_path)
    if success and output:
        return [b.strip() for b in output.split("\n") if b.strip()]
    return []


# GitHub CLI (gh) wrapper functions

def run_gh_command(args: List[str], cwd: Optional[str] = None) -> Tuple[bool, str]:
    """Run a gh command and return (success, output)."""
    try:
        result = subprocess.run(
            ["gh"] + args,
            cwd=cwd,
            capture_output=True,
            text=True
        )
        output = result.stdout + result.stderr
        return result.returncode == 0, output.strip()
    except FileNotFoundError:
        return False, "GitHub CLI (gh) not installed. Run: brew install gh"
    except Exception as e:
        return False, str(e)


def gh_auth_status() -> Tuple[bool, str]:
    """Check if gh is authenticated."""
    return run_gh_command(["auth", "status"])


def gh_create_pr(repo_path: str, title: str, body: str = "") -> Tuple[bool, str]:
    """Create a pull request for current branch."""
    args = ["pr", "create", "--title", title]
    if body:
        args.extend(["--body", body])
    return run_gh_command(args, cwd=repo_path)


def gh_list_prs(repo_path: str) -> Tuple[bool, str]:
    """List open pull requests."""
    return run_gh_command(["pr", "list"], cwd=repo_path)


def gh_view_pr(repo_path: str, pr_number: str = "") -> Tuple[bool, str]:
    """View pull request details."""
    args = ["pr", "view"]
    if pr_number:
        args.append(pr_number)
    return run_gh_command(args, cwd=repo_path)


def gh_create_issue(repo_path: str, title: str, body: str = "") -> Tuple[bool, str]:
    """Create a new issue."""
    args = ["issue", "create", "--title", title]
    if body:
        args.extend(["--body", body])
    return run_gh_command(args, cwd=repo_path)


def gh_list_issues(repo_path: str) -> Tuple[bool, str]:
    """List open issues."""
    return run_gh_command(["issue", "list"], cwd=repo_path)


def gh_repo_view(repo_path: str) -> Tuple[bool, str]:
    """View repository info."""
    return run_gh_command(["repo", "view"], cwd=repo_path)


def gh_open_repo(repo_path: str) -> Tuple[bool, str]:
    """Open repository in browser."""
    return run_gh_command(["repo", "view", "--web"], cwd=repo_path)


# Additional git commands for new features

def git_is_repo(repo_path: str) -> Tuple[bool, str]:
    """
    Check whether the given path is a valid Git repository.
    Returns (True, '') if valid, otherwise (False, error_message).
    """
    if not repo_path:
        return False, "No path provided."

    # Ask git directly if we're inside a working tree
    success, output = run_git_command(
        ["rev-parse", "--is-inside-work-tree"],
        cwd=repo_path
    )

    if success:
        return True, ""

    return False, output or "Not a Git repository."

def git_changed_files(repo_path: str) -> List[str]:
    """Get list of changed/untracked files."""
    files = []
    # Get modified and staged files
    success, output = run_git_command(["status", "--porcelain"], cwd=repo_path)
    if success and output:
        for line in output.split("\n"):
            if line.strip():
                # Status is first 2 chars, filename follows
                filename = line[3:].strip()
                # Handle renamed files (show new name)
                if " -> " in filename:
                    filename = filename.split(" -> ")[1]
                files.append(filename)
    return files


def git_add_files(repo_path: str, files: List[str]) -> Tuple[bool, str]:
    """Stage specific files."""
    if not files:
        return False, "No files to stage"
    return run_git_command(["add"] + files, cwd=repo_path)


def git_reset_soft(repo_path: str) -> Tuple[bool, str]:
    """Undo last commit, keeping changes staged."""
    return run_git_command(["reset", "--soft", "HEAD~1"], cwd=repo_path)


def git_log(repo_path: str, count: int = 10) -> Tuple[bool, str]:
    """Get recent commit history."""
    return run_git_command(
        ["log", f"-{count}", "--oneline", "--decorate"],
        cwd=repo_path
    )


def git_log_detailed(repo_path: str, count: int = 5) -> Tuple[bool, str]:
    """Get detailed commit history."""
    return run_git_command(
        ["log", f"-{count}", "--pretty=format:%h | %an | %ar | %s"],
        cwd=repo_path
    )


def git_diff(repo_path: str, staged: bool = False) -> Tuple[bool, str]:
    args = ["diff"]
    if staged:
        args.append("--staged")
    return run_git_command(args, cwd=repo_path)
