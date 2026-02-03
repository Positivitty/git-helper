"""Git Helper GUI - A simple interface for common Git operations."""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

import git_commands


class GitHelperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Git Helper")
        self.geometry("600x650")
        self.minsize(500, 550)

        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")

        self.repo_path = ""

        self.create_widgets()

    def create_widgets(self):
        # Repository section
        repo_frame = ctk.CTkFrame(self)
        repo_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(repo_frame, text="Repository:").pack(side="left", padx=5)

        self.repo_entry = ctk.CTkEntry(repo_frame, width=350)
        self.repo_entry.pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(repo_frame, text="Browse", width=80, command=self.browse_repo).pack(side="left", padx=5)

        # Current branch display
        self.branch_label = ctk.CTkLabel(self, text="Current Branch: (none)")
        self.branch_label.pack(anchor="w", padx=15)

        # Action buttons frame
        actions_frame = ctk.CTkFrame(self)
        actions_frame.pack(fill="x", padx=10, pady=10)

        # Row 1: Clone, Pull, Push
        row1 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row1.pack(fill="x", pady=5)

        ctk.CTkButton(row1, text="Clone", width=100, command=self.clone_repo).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="Pull", width=100, command=self.pull).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="Push", width=100, command=self.push).pack(side="left", padx=5, expand=True)

        # Row 2: Add All, Commit, Status
        row2 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row2.pack(fill="x", pady=5)

        ctk.CTkButton(row2, text="Add All", width=100, command=self.add_all).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Commit", width=100, command=self.commit).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Status", width=100, command=self.status).pack(side="left", padx=5, expand=True)

        # Branch section
        branch_frame = ctk.CTkFrame(self)
        branch_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(branch_frame, text="Branches:").pack(side="left", padx=5)

        self.branch_dropdown = ctk.CTkComboBox(branch_frame, width=200, values=[], command=self.switch_branch)
        self.branch_dropdown.pack(side="left", padx=5)

        ctk.CTkButton(branch_frame, text="Refresh", width=70, command=self.refresh_branches).pack(side="left", padx=5)
        ctk.CTkButton(branch_frame, text="New", width=70, command=self.new_branch).pack(side="left", padx=5)
        ctk.CTkButton(branch_frame, text="Merge", width=70, command=self.merge_branch).pack(side="left", padx=5)

        # GitHub section
        github_frame = ctk.CTkFrame(self)
        github_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(github_frame, text="GitHub:").pack(side="left", padx=5)

        ctk.CTkButton(github_frame, text="Create PR", width=80, command=self.create_pr).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="List PRs", width=80, command=self.list_prs).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="Create Issue", width=90, command=self.create_issue).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="List Issues", width=80, command=self.list_issues).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="Open in Browser", width=110, command=self.open_in_browser).pack(side="left", padx=5)

        # Output section
        output_label = ctk.CTkLabel(self, text="Output:")
        output_label.pack(anchor="w", padx=15)

        self.output_text = ctk.CTkTextbox(self, height=200)
        self.output_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def log_output(self, message: str):
        """Add message to output area."""
        self.output_text.insert("end", message + "\n")
        self.output_text.see("end")

    def clear_output(self):
        """Clear the output area."""
        self.output_text.delete("1.0", "end")

    def check_repo_selected(self) -> bool:
        """Check if a repository is selected."""
        if not self.repo_path:
            messagebox.showwarning("No Repository", "Please select a repository first.")
            return False
        return True

    def browse_repo(self):
        """Open folder picker to select repository."""
        path = filedialog.askdirectory(title="Select Git Repository")
        if path:
            self.repo_path = path
            self.repo_entry.delete(0, "end")
            self.repo_entry.insert(0, path)
            self.update_current_branch()
            self.refresh_branches()
            self.log_output(f"Selected repository: {path}")

    def update_current_branch(self):
        """Update the current branch display."""
        if self.repo_path:
            success, branch = git_commands.git_current_branch(self.repo_path)
            if success and branch:
                self.branch_label.configure(text=f"Current Branch: {branch}")
            else:
                self.branch_label.configure(text="Current Branch: (unknown)")
        else:
            self.branch_label.configure(text="Current Branch: (none)")

    def refresh_branches(self):
        """Refresh the branch dropdown."""
        if not self.repo_path:
            return
        branches = git_commands.git_local_branches(self.repo_path)
        self.branch_dropdown.configure(values=branches)
        if branches:
            success, current = git_commands.git_current_branch(self.repo_path)
            if success and current in branches:
                self.branch_dropdown.set(current)
            else:
                self.branch_dropdown.set(branches[0])

    def clone_repo(self):
        """Clone a repository."""
        dialog = ctk.CTkInputDialog(text="Enter repository URL:", title="Clone Repository")
        url = dialog.get_input()
        if not url:
            return

        dest = filedialog.askdirectory(title="Select Destination Folder")
        if not dest:
            return

        repo_name = url.rstrip("/").split("/")[-1].replace(".git", "")
        full_path = os.path.join(dest, repo_name)

        self.log_output(f"Cloning {url}...")
        success, output = git_commands.git_clone(url, full_path)
        self.log_output(output)

        if success:
            self.repo_path = full_path
            self.repo_entry.delete(0, "end")
            self.repo_entry.insert(0, full_path)
            self.update_current_branch()
            self.refresh_branches()
            self.log_output("Clone completed!")

    def status(self):
        """Show git status."""
        if not self.check_repo_selected():
            return
        self.log_output("$ git status")
        success, output = git_commands.git_status(self.repo_path)
        self.log_output(output)

    def add_all(self):
        """Stage all changes."""
        if not self.check_repo_selected():
            return
        self.log_output("$ git add .")
        success, output = git_commands.git_add(self.repo_path)
        if success:
            self.log_output("All changes staged.")
        else:
            self.log_output(output or "Failed to stage changes.")

    def commit(self):
        """Commit staged changes."""
        if not self.check_repo_selected():
            return

        dialog = ctk.CTkInputDialog(text="Enter commit message:", title="Commit")
        message = dialog.get_input()
        if not message:
            return

        self.log_output(f'$ git commit -m "{message}"')
        success, output = git_commands.git_commit(self.repo_path, message)
        self.log_output(output)
        self.update_current_branch()

    def push(self):
        """Push to remote."""
        if not self.check_repo_selected():
            return
        self.log_output("$ git push")
        success, output = git_commands.git_push(self.repo_path)
        self.log_output(output)

    def pull(self):
        """Pull from remote."""
        if not self.check_repo_selected():
            return
        self.log_output("$ git pull")
        success, output = git_commands.git_pull(self.repo_path)
        self.log_output(output)
        self.update_current_branch()
        self.refresh_branches()

    def switch_branch(self, branch: str):
        """Switch to selected branch."""
        if not self.repo_path or not branch:
            return
        self.log_output(f"$ git checkout {branch}")
        success, output = git_commands.git_checkout(self.repo_path, branch)
        self.log_output(output)
        self.update_current_branch()

    def new_branch(self):
        """Create a new branch."""
        if not self.check_repo_selected():
            return

        dialog = ctk.CTkInputDialog(text="Enter new branch name:", title="New Branch")
        name = dialog.get_input()
        if not name:
            return

        self.log_output(f"$ git checkout -b {name}")
        success, output = git_commands.git_create_branch(self.repo_path, name)
        self.log_output(output)
        if success:
            self.update_current_branch()
            self.refresh_branches()

    def merge_branch(self):
        """Merge a branch into current."""
        if not self.check_repo_selected():
            return

        branches = git_commands.git_local_branches(self.repo_path)
        success, current = git_commands.git_current_branch(self.repo_path)

        if current in branches:
            branches.remove(current)

        if not branches:
            messagebox.showinfo("Merge", "No other branches to merge.")
            return

        dialog = ctk.CTkInputDialog(
            text=f"Enter branch to merge into {current}:\n({', '.join(branches)})",
            title="Merge Branch"
        )
        branch = dialog.get_input()
        if not branch:
            return

        self.log_output(f"$ git merge {branch}")
        success, output = git_commands.git_merge(self.repo_path, branch)
        self.log_output(output)
        self.update_current_branch()

    # GitHub operations

    def check_gh_auth(self) -> bool:
        """Check if GitHub CLI is authenticated."""
        success, output = git_commands.gh_auth_status()
        if not success:
            self.log_output("GitHub CLI not authenticated.")
            self.log_output("Run 'gh auth login' in terminal to authenticate.")
            return False
        return True

    def create_pr(self):
        """Create a pull request."""
        if not self.check_repo_selected():
            return
        if not self.check_gh_auth():
            return

        dialog = ctk.CTkInputDialog(text="Enter PR title:", title="Create Pull Request")
        title = dialog.get_input()
        if not title:
            return

        dialog = ctk.CTkInputDialog(text="Enter PR description (optional):", title="Create Pull Request")
        body = dialog.get_input() or ""

        self.log_output(f"Creating PR: {title}")
        success, output = git_commands.gh_create_pr(self.repo_path, title, body)
        self.log_output(output)

    def list_prs(self):
        """List open pull requests."""
        if not self.check_repo_selected():
            return
        if not self.check_gh_auth():
            return

        self.log_output("$ gh pr list")
        success, output = git_commands.gh_list_prs(self.repo_path)
        if output:
            self.log_output(output)
        else:
            self.log_output("No open pull requests.")

    def create_issue(self):
        """Create an issue."""
        if not self.check_repo_selected():
            return
        if not self.check_gh_auth():
            return

        dialog = ctk.CTkInputDialog(text="Enter issue title:", title="Create Issue")
        title = dialog.get_input()
        if not title:
            return

        dialog = ctk.CTkInputDialog(text="Enter issue description (optional):", title="Create Issue")
        body = dialog.get_input() or ""

        self.log_output(f"Creating issue: {title}")
        success, output = git_commands.gh_create_issue(self.repo_path, title, body)
        self.log_output(output)

    def list_issues(self):
        """List open issues."""
        if not self.check_repo_selected():
            return
        if not self.check_gh_auth():
            return

        self.log_output("$ gh issue list")
        success, output = git_commands.gh_list_issues(self.repo_path)
        if output:
            self.log_output(output)
        else:
            self.log_output("No open issues.")

    def open_in_browser(self):
        """Open repository in browser."""
        if not self.check_repo_selected():
            return
        if not self.check_gh_auth():
            return

        self.log_output("Opening repository in browser...")
        success, output = git_commands.gh_open_repo(self.repo_path)
        if not success:
            self.log_output(output)


if __name__ == "__main__":
    app = GitHelperApp()
    app.mainloop()
