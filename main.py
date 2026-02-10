"""Git Helper GUI - A simple interface for common Git operations."""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

import git_commands

# ASCII Art Logo
ASCII_LOGO = """
   _______ __     __  __     __
  / ____(_) /_   / / / /__  / /___  ___  _____
 / / __/ / __/  / /_/ / _ \/ / __ \/ _ \/ ___/
/ /_/ / / /_   / __  /  __/ / /_/ /  __/ /
\____/_/\__/  /_/ /_/\___/_/ .___/\___/_/
                          /_/
"""


class FileStagingWindow(ctk.CTkToplevel):
    """Window for selecting specific files to stage."""

    def __init__(self, parent, repo_path: str, callback):
        super().__init__(parent)
        self.title("Stage Files")
        self.geometry("500x400")
        self.repo_path = repo_path
        self.callback = callback
        self.checkboxes = []

        self.create_widgets()
        self.grab_set()  # Make modal

    def create_widgets(self):
        # Header
        header = ctk.CTkLabel(self, text="Select files to stage:", font=("", 14, "bold"))
        header.pack(pady=10)

        # Scrollable frame for checkboxes
        scroll_frame = ctk.CTkScrollableFrame(self, height=250)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Get changed files
        files = git_commands.git_changed_files(self.repo_path)

        if not files:
            ctk.CTkLabel(scroll_frame, text="No changed files found.").pack(pady=20)
        else:
            for f in files:
                var = ctk.StringVar(value="")
                cb = ctk.CTkCheckBox(scroll_frame, text=f, variable=var, onvalue=f, offvalue="")
                cb.pack(anchor="w", pady=2)
                self.checkboxes.append((f, var))

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(btn_frame, text="Select All", width=100, command=self.select_all).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Select None", width=100, command=self.select_none).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Stage Selected", width=120, command=self.stage_selected).pack(side="right", padx=5)
        ctk.CTkButton(btn_frame, text="Cancel", width=80, command=self.destroy).pack(side="right", padx=5)

    def select_all(self):
        for filename, var in self.checkboxes:
            var.set(filename)

    def select_none(self):
        for _, var in self.checkboxes:
            var.set("")

    def stage_selected(self):
        selected = [var.get() for _, var in self.checkboxes if var.get()]
        if selected:
            self.callback(selected)
        self.destroy()


class CommitHistoryWindow(ctk.CTkToplevel):
    """Window for viewing commit history."""

    def __init__(self, parent, repo_path: str):
        super().__init__(parent)
        self.title("Commit History")
        self.geometry("700x500")
        self.repo_path = repo_path

        self.create_widgets()

    def create_widgets(self):
        # Header with ASCII decoration
        header_text = """
  _    _ _     _
 | |  | (_)   | |
 | |__| |_ ___| |_ ___  _ __ _   _
 |  __  | / __| __/ _ \| '__| | | |
 | |  | | \__ \ || (_) | |  | |_| |
 |_|  |_|_|___/\__\___/|_|   \__, |
                              __/ |
                             |___/
"""
        header = ctk.CTkLabel(self, text=header_text, font=("Courier", 10), justify="left")
        header.pack(pady=5)

        # Commit list
        self.history_text = ctk.CTkTextbox(self, font=("Courier", 12))
        self.history_text.pack(fill="both", expand=True, padx=10, pady=5)

        # Load history
        success, output = git_commands.git_log_detailed(self.repo_path, 20)
        if success and output:
            self.history_text.insert("1.0", "HASH     | AUTHOR          | WHEN         | MESSAGE\n")
            self.history_text.insert("end", "-" * 70 + "\n")
            self.history_text.insert("end", output)
        else:
            self.history_text.insert("1.0", "No commit history found.")

        # Close button
        ctk.CTkButton(self, text="Close", command=self.destroy).pack(pady=10)

class DiffViewerWindow(ctk.CTkToplevel):
    """Window for viewing git diff before committing."""

    def __init__(self, parent, repo_path: str):
        super().__init__(parent)
        self.title("Diff Viewer")
        self.geometry("800x550")
        self.repo_path = repo_path
        self.create_widgets()

    def create_widgets(self):
        header = ctk.CTkLabel(self, text="Diff Viewer", font=("", 14, "bold"))
        header.pack(pady=(10, 5), anchor="w", padx=10)

        tabview = ctk.CTkTabview(self)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)

        tab_unstaged = tabview.add("Unstaged")
        tab_staged = tabview.add("Staged")

        unstaged_text = ctk.CTkTextbox(tab_unstaged, font=("Courier", 11), wrap="none")
        unstaged_text.pack(fill="both", expand=True, padx=5, pady=5)

        staged_text = ctk.CTkTextbox(tab_staged, font=("Courier", 11), wrap="none")
        staged_text.pack(fill="both", expand=True, padx=5, pady=5)

        # Load diffs
        s1, out1 = git_commands.git_diff(self.repo_path, staged=False)
        if not out1:
            out1 = "No changes to show."
        unstaged_text.insert("1.0", out1 if s1 else f"Error:\n{out1}")

        s2, out2 = git_commands.git_diff(self.repo_path, staged=True)
        if not out2:
            out2 = "No staged changes to show."
        staged_text.insert("1.0", out2 if s2 else f"Error:\n{out2}")

        ctk.CTkButton(self, text="Close", command=self.destroy).pack(pady=(0, 10))


class GitHelperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Git Helper")
        self.geometry("650x750")
        self.minsize(550, 650)

        ctk.set_appearance_mode("dark")  # Start with dark mode
        ctk.set_default_color_theme("blue")

        self.repo_path = ""
        self.is_dark_mode = True

        self.create_widgets()
        self.show_welcome()

    def show_welcome(self):
        """Show welcome ASCII art in output."""
        welcome = ASCII_LOGO + "\n  Welcome! Select a repository to get started.\n"
        self.output_text.insert("1.0", welcome)

    def create_widgets(self):
        # Header with ASCII logo and theme toggle
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=10, pady=5)

        logo_label = ctk.CTkLabel(header_frame, text=ASCII_LOGO, font=("Courier", 8), justify="left")
        logo_label.pack(side="left", padx=5)

        # Theme toggle
        self.theme_btn = ctk.CTkButton(
            header_frame, text="Light Mode", width=100,
            command=self.toggle_theme
        )
        self.theme_btn.pack(side="right", padx=10, pady=10)

        # Repository section
        repo_frame = ctk.CTkFrame(self)
        repo_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(repo_frame, text="Repository:").pack(side="left", padx=5)

        self.repo_entry = ctk.CTkEntry(repo_frame, width=350)
        self.repo_entry.pack(side="left", padx=5, expand=True, fill="x")

        ctk.CTkButton(repo_frame, text="Browse", width=80, command=self.browse_repo).pack(side="left", padx=5)

        # Current branch display
        self.branch_label = ctk.CTkLabel(self, text="Current Branch: (none)")
        self.branch_label.pack(anchor="w", padx=15)

        # Action buttons frame
        actions_frame = ctk.CTkFrame(self)
        actions_frame.pack(fill="x", padx=10, pady=5)

        # Row 1: Clone, Pull, Push
        row1 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row1.pack(fill="x", pady=5)

        ctk.CTkButton(row1, text="Clone", width=100, command=self.clone_repo).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="Pull", width=100, command=self.pull).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="Push", width=100, command=self.push).pack(side="left", padx=5, expand=True)

        # Row 2: Add All, Stage Files, Commit, Status
        row2 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row2.pack(fill="x", pady=5)

        ctk.CTkButton(row2, text="Add All", width=90, command=self.add_all).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Stage Files", width=90, command=self.stage_files).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Commit", width=90, command=self.commit).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Status", width=90, command=self.status).pack(side="left", padx=5, expand=True)

        # Row 3: History
        row3 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row3.pack(fill="x", pady=5)

        ctk.CTkButton(row3, text="View History", width=120, command=self.view_history).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row3, text="Quick Log", width=120, command=self.quick_log).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row3, text="Diff Viewer", width=120, command=self.view_diff).pack(side="left", padx=5, expand=True)

        # Branch section
        branch_frame = ctk.CTkFrame(self)
        branch_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(branch_frame, text="Branches:").pack(side="left", padx=5)

        self.branch_dropdown = ctk.CTkComboBox(branch_frame, width=180, values=[], command=self.switch_branch)
        self.branch_dropdown.pack(side="left", padx=5)

        ctk.CTkButton(branch_frame, text="Refresh", width=70, command=self.refresh_branches).pack(side="left", padx=5)
        ctk.CTkButton(branch_frame, text="New", width=70, command=self.new_branch).pack(side="left", padx=5)
        ctk.CTkButton(branch_frame, text="Merge", width=70, command=self.merge_branch).pack(side="left", padx=5)

        # GitHub section
        github_frame = ctk.CTkFrame(self)
        github_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(github_frame, text="GitHub:").pack(side="left", padx=5)

        ctk.CTkButton(github_frame, text="Create PR", width=80, command=self.create_pr).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="List PRs", width=70, command=self.list_prs).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="New Issue", width=80, command=self.create_issue).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="Issues", width=60, command=self.list_issues).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="Open Web", width=80, command=self.open_in_browser).pack(side="left", padx=5)

        # Output section
        output_header = ctk.CTkFrame(self, fg_color="transparent")
        output_header.pack(fill="x", padx=10)

        ctk.CTkLabel(output_header, text="Output:").pack(side="left")
        ctk.CTkButton(output_header, text="Clear", width=60, command=self.clear_output).pack(side="right")

        self.output_text = ctk.CTkTextbox(self, height=200, font=("Courier", 11))
        self.output_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def toggle_theme(self):
        """Toggle between dark and light mode."""
        if self.is_dark_mode:
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="Dark Mode")
            self.is_dark_mode = False
            self.log_output("Switched to Light Mode")
        else:
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="Light Mode")
            self.is_dark_mode = True
            self.log_output("Switched to Dark Mode")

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
        path = filedialog.askdirectory(title="Select Git Repository")
        if path:
            if not git_commands.git_is_repo(path):
                messagebox.showerror("Not a Git Repo", "That folder is not a Git repository (no .git found).")
                return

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

    def stage_files(self):
        """Open file staging window."""
        if not self.check_repo_selected():
            return
        FileStagingWindow(self, self.repo_path, self.on_files_staged)

    def on_files_staged(self, files):
        """Callback when files are staged from the staging window."""
        self.log_output(f"$ git add {' '.join(files)}")
        success, output = git_commands.git_add_files(self.repo_path, files)
        if success:
            self.log_output(f"Staged {len(files)} file(s).")
        else:
            self.log_output(output or "Failed to stage files.")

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

    def view_history(self):
        """Open commit history window."""
        if not self.check_repo_selected():
            return
        CommitHistoryWindow(self, self.repo_path)

    def view_diff(self):
        """Open diff viewer window."""
        if not self.check_repo_selected():
            return
        DiffViewerWindow(self, self.repo_path)

    def quick_log(self):
        """Show quick log in output."""
        if not self.check_repo_selected():
            return
        self.log_output("$ git log --oneline -10")
        success, output = git_commands.git_log(self.repo_path, 10)
        if success:
            self.log_output(output)
        else:
            self.log_output("No commits found.")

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
