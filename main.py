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

# Workflow guides
WORKFLOW_PUSH = """
=== HOW TO PUSH YOUR CHANGES ===

Follow these steps in order:

  STEP 1: Select Repository
  Click [Browse] and choose your project folder

  STEP 2: Stage Your Changes
  Click [Add All] to stage all changed files
  (Or use [Stage Files] to pick specific files)

  STEP 3: Commit
  Click [Commit] and enter a message describing your changes
  Example: "Added login feature" or "Fixed button bug"

  STEP 4: Push to GitHub
  Click [Push] to upload your commit to GitHub

TIP: Use [Status] anytime to see what files changed!
"""

WORKFLOW_PULL = """
=== HOW TO GET LATEST CHANGES ===

Follow these steps:

  STEP 1: Select Repository
  Click [Browse] and choose your project folder

  STEP 2: Pull Changes
  Click [Pull] to download the latest code from GitHub

That's it! Your local code is now up to date.
"""

WORKFLOW_CLONE = """
=== HOW TO CLONE A REPOSITORY ===

Follow these steps:

  STEP 1: Get the Repository URL
  Go to GitHub, find the repo, click green "Code" button
  Copy the HTTPS URL (looks like: https://github.com/user/repo.git)

  STEP 2: Clone
  Click [Clone] in this app
  Paste the URL when asked
  Choose where to save the project on your computer

  STEP 3: Done!
  The repository is now on your computer and selected
"""

WORKFLOW_BRANCH = """
=== HOW TO WORK WITH BRANCHES ===

Branches let you work on features without affecting the main code.

  TO CREATE A NEW BRANCH:
  1. Click [New] in the Branches section
  2. Enter a name (e.g., "my-feature" or "bugfix-login")
  3. You're now on the new branch!

  TO SWITCH BRANCHES:
  Use the dropdown menu and select the branch you want

  TO MERGE A BRANCH:
  1. Switch to the branch you want to merge INTO (usually "main")
  2. Click [Merge]
  3. Enter the name of the branch you want to merge FROM
"""


class WizardWindow(ctk.CTkToplevel):
    """Step-by-step wizard for common workflows."""

    def __init__(self, parent, workflow_type: str, repo_path: str, callbacks: dict):
        super().__init__(parent)
        self.parent = parent
        self.repo_path = repo_path
        self.callbacks = callbacks
        self.workflow_type = workflow_type
        self.current_step = 0

        self.title(f"Wizard: {workflow_type}")
        self.geometry("500x450")
        self.grab_set()

        if workflow_type == "Push Changes":
            self.steps = [
                ("Step 1: Check Status", "First, let's see what files have changed.", self.do_status),
                ("Step 2: Stage Files", "Now stage (prepare) your changes for commit.", self.do_add),
                ("Step 3: Commit", "Create a commit with a message describing your changes.", self.do_commit),
                ("Step 4: Push", "Upload your commit to GitHub!", self.do_push),
            ]
        elif workflow_type == "Pull Changes":
            self.steps = [
                ("Step 1: Check Status", "Let's make sure you don't have uncommitted changes.", self.do_status),
                ("Step 2: Pull", "Download the latest code from GitHub.", self.do_pull),
            ]

        self.create_widgets()
        self.show_step()

    def create_widgets(self):
        # Progress indicator
        self.progress_label = ctk.CTkLabel(self, text="", font=("", 12))
        self.progress_label.pack(pady=10)

        # Step title
        self.step_title = ctk.CTkLabel(self, text="", font=("", 16, "bold"))
        self.step_title.pack(pady=5)

        # Step description
        self.step_desc = ctk.CTkLabel(self, text="", font=("", 12), wraplength=400)
        self.step_desc.pack(pady=10)

        # Action button
        self.action_btn = ctk.CTkButton(self, text="Do This Step", width=200, height=40, command=self.do_action)
        self.action_btn.pack(pady=15)

        # Output area
        self.output_text = ctk.CTkTextbox(self, height=150, font=("Courier", 11))
        self.output_text.pack(fill="both", expand=True, padx=10, pady=5)

        # Navigation buttons
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", padx=10, pady=10)

        self.back_btn = ctk.CTkButton(nav_frame, text="< Back", width=80, command=self.prev_step)
        self.back_btn.pack(side="left")

        self.skip_btn = ctk.CTkButton(nav_frame, text="Skip >", width=80, command=self.next_step)
        self.skip_btn.pack(side="left", padx=10)

        self.done_btn = ctk.CTkButton(nav_frame, text="Done", width=80, command=self.destroy)
        self.done_btn.pack(side="right")

    def show_step(self):
        if self.current_step >= len(self.steps):
            self.step_title.configure(text="All Done!")
            self.step_desc.configure(text="You've completed all the steps. Your changes should now be on GitHub!")
            self.action_btn.pack_forget()
            self.skip_btn.pack_forget()
            return

        title, desc, _ = self.steps[self.current_step]
        self.progress_label.configure(text=f"Step {self.current_step + 1} of {len(self.steps)}")
        self.step_title.configure(text=title)
        self.step_desc.configure(text=desc)

        self.back_btn.configure(state="normal" if self.current_step > 0 else "disabled")

    def do_action(self):
        if self.current_step < len(self.steps):
            _, _, action = self.steps[self.current_step]
            action()

    def next_step(self):
        self.current_step += 1
        self.show_step()

    def prev_step(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.show_step()

    def log(self, message: str):
        self.output_text.insert("end", message + "\n")
        self.output_text.see("end")

    def do_status(self):
        self.log("$ git status")
        success, output = git_commands.git_status(self.repo_path)
        self.log(output)
        self.log("\n[Status complete - click 'Skip >' to continue]")

    def do_add(self):
        self.log("$ git add .")
        success, output = git_commands.git_add(self.repo_path)
        if success:
            self.log("All files staged successfully!")
            self.log("\n[Files staged - click 'Skip >' to continue]")
        else:
            self.log(output or "Failed to stage files")

    def do_commit(self):
        dialog = ctk.CTkInputDialog(text="Enter a commit message:\n(Describe what you changed)", title="Commit Message")
        message = dialog.get_input()
        if not message:
            self.log("Commit cancelled - no message entered")
            return

        self.log(f'$ git commit -m "{message}"')
        success, output = git_commands.git_commit(self.repo_path, message)
        self.log(output)
        if success:
            self.log("\n[Commit created - click 'Skip >' to continue]")

    def do_push(self):
        self.log("$ git push")
        success, output = git_commands.git_push(self.repo_path)
        self.log(output)
        if success:
            self.log("\n=== SUCCESS! Your changes are now on GitHub! ===")
        self.next_step()

    def do_pull(self):
        self.log("$ git pull")
        success, output = git_commands.git_pull(self.repo_path)
        self.log(output)
        if success:
            self.log("\n=== SUCCESS! You have the latest code! ===")
        self.next_step()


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
        self.grab_set()

    def create_widgets(self):
        header = ctk.CTkLabel(self, text="Select files to stage:", font=("", 14, "bold"))
        header.pack(pady=10)

        scroll_frame = ctk.CTkScrollableFrame(self, height=250)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=5)

        files = git_commands.git_changed_files(self.repo_path)

        if not files:
            ctk.CTkLabel(scroll_frame, text="No changed files found.").pack(pady=20)
        else:
            for f in files:
                var = ctk.StringVar(value="")
                cb = ctk.CTkCheckBox(scroll_frame, text=f, variable=var, onvalue=f, offvalue="")
                cb.pack(anchor="w", pady=2)
                self.checkboxes.append((f, var))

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

        self.history_text = ctk.CTkTextbox(self, font=("Courier", 12))
        self.history_text.pack(fill="both", expand=True, padx=10, pady=5)

        success, output = git_commands.git_log_detailed(self.repo_path, 20)
        if success and output:
            self.history_text.insert("1.0", "HASH     | AUTHOR          | WHEN         | MESSAGE\n")
            self.history_text.insert("end", "-" * 70 + "\n")
            self.history_text.insert("end", output)
        else:
            self.history_text.insert("1.0", "No commit history found.")

        ctk.CTkButton(self, text="Close", command=self.destroy).pack(pady=10)


class HelpWindow(ctk.CTkToplevel):
    """Window showing help guides."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Help & Guides")
        self.geometry("550x600")
        self.create_widgets()

    def create_widgets(self):
        # Tab view for different guides
        tabview = ctk.CTkTabview(self)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)

        # Push guide
        push_tab = tabview.add("Push Changes")
        push_text = ctk.CTkTextbox(push_tab, font=("Courier", 12))
        push_text.pack(fill="both", expand=True)
        push_text.insert("1.0", WORKFLOW_PUSH)

        # Pull guide
        pull_tab = tabview.add("Pull Changes")
        pull_text = ctk.CTkTextbox(pull_tab, font=("Courier", 12))
        pull_text.pack(fill="both", expand=True)
        pull_text.insert("1.0", WORKFLOW_PULL)

        # Clone guide
        clone_tab = tabview.add("Clone Repo")
        clone_text = ctk.CTkTextbox(clone_tab, font=("Courier", 12))
        clone_text.pack(fill="both", expand=True)
        clone_text.insert("1.0", WORKFLOW_CLONE)

        # Branch guide
        branch_tab = tabview.add("Branches")
        branch_text = ctk.CTkTextbox(branch_tab, font=("Courier", 12))
        branch_text.pack(fill="both", expand=True)
        branch_text.insert("1.0", WORKFLOW_BRANCH)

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
        self.geometry("700x850")
        self.minsize(600, 750)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.repo_path = ""
        self.is_dark_mode = True
        self.info_mode = False

        self.create_widgets()
        self.show_welcome()

    def show_welcome(self):
        welcome = ASCII_LOGO + """
  Welcome to Git Helper!

  NEW TO GIT? Click [Help/Guide] for step-by-step instructions!

  QUICK START:
  1. Click [Browse] to select your project folder
  2. Use the Wizards below for guided workflows
"""
        self.output_text.insert("1.0", welcome)

    def create_widgets(self):
        # Header with logo, help, and theme toggle
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=10, pady=5)

        logo_label = ctk.CTkLabel(header_frame, text=ASCII_LOGO, font=("Courier", 8), justify="left")
        logo_label.pack(side="left", padx=5)

        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.pack(side="right", padx=10)

        ctk.CTkButton(btn_frame, text="Help/Guide", width=90, command=self.show_help).pack(pady=2)
        self.theme_btn = ctk.CTkButton(btn_frame, text="Light Mode", width=90, command=self.toggle_theme)
        self.theme_btn.pack(pady=2)
        self.info_btn = ctk.CTkButton(
            btn_frame, text="ⓘ", width=30, height=30,
            font=("", 16, "bold"),
            fg_color="#555555", hover_color="#777777",
            corner_radius=15,
            command=self.toggle_info_mode
        )
        self.info_btn.pack(pady=2)

        # Repository section
        repo_frame = ctk.CTkFrame(self)
        repo_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(repo_frame, text="Repository:").pack(side="left", padx=5)
        self.repo_entry = ctk.CTkEntry(repo_frame, width=400)
        self.repo_entry.pack(side="left", padx=5, expand=True, fill="x")
        ctk.CTkButton(repo_frame, text="Browse", width=80, command=self.browse_repo).pack(side="left", padx=5)

        # Current branch display
        self.branch_label = ctk.CTkLabel(self, text="Current Branch: (none)")
        self.branch_label.pack(anchor="w", padx=15)

        # === WIZARDS SECTION (for beginners) ===
        wizard_frame = ctk.CTkFrame(self)
        wizard_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(wizard_frame, text="GUIDED WIZARDS (for beginners):", font=("", 12, "bold")).pack(anchor="w", padx=5, pady=5)

        wizard_btns = ctk.CTkFrame(wizard_frame, fg_color="transparent")
        wizard_btns.pack(fill="x", pady=5)

        ctk.CTkButton(wizard_btns, text="Push Wizard", width=140, height=35,
                     fg_color="#28a745", hover_color="#218838",
                     command=self.push_wizard).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(wizard_btns, text="Pull Wizard", width=140, height=35,
                     fg_color="#17a2b8", hover_color="#138496",
                     command=self.pull_wizard).pack(side="left", padx=5, expand=True)

        # === QUICK ACTIONS ===
        actions_frame = ctk.CTkFrame(self)
        actions_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(actions_frame, text="QUICK ACTIONS:", font=("", 12, "bold")).pack(anchor="w", padx=5, pady=5)

        # Row 1
        row1 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row1.pack(fill="x", pady=3)

        ctk.CTkButton(row1, text="1. Add All", width=90, command=self.add_all).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="2. Commit", width=90, command=self.commit).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="3. Push", width=90, command=self.push).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row1, text="Status", width=90, command=self.status).pack(side="left", padx=5, expand=True)

        # Row 2
        row2 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row2.pack(fill="x", pady=3)

        ctk.CTkButton(row2, text="Clone", width=90, command=self.clone_repo).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Pull", width=90, command=self.pull).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Stage Files", width=90, command=self.stage_files).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="History", width=90, command=self.view_history).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row2, text="Undo Commit", width=90, command=self.undo_commit).pack(side="left", padx=5, expand=True)

        # Row 3: Tools
        row3 = ctk.CTkFrame(actions_frame, fg_color="transparent")
        row3.pack(fill="x", pady=5)

        ctk.CTkButton(row3, text="Quick Log", width=120, command=self.quick_log).pack(side="left", padx=5, expand=True)
        ctk.CTkButton(row3, text="Diff Viewer", width=120, command=self.view_diff).pack(side="left", padx=5, expand=True)


        # Branch section
        branch_frame = ctk.CTkFrame(self)
        branch_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(branch_frame, text="BRANCHES:", font=("", 12, "bold")).pack(side="left", padx=5)
        self.branch_dropdown = ctk.CTkComboBox(branch_frame, width=160, values=[], command=self.switch_branch)
        self.branch_dropdown.pack(side="left", padx=5)
        ctk.CTkButton(branch_frame, text="Refresh", width=70, command=self.refresh_branches).pack(side="left", padx=3)
        ctk.CTkButton(branch_frame, text="New", width=60, command=self.new_branch).pack(side="left", padx=3)
        ctk.CTkButton(branch_frame, text="Merge", width=60, command=self.merge_branch).pack(side="left", padx=3)

        # GitHub section
        github_frame = ctk.CTkFrame(self)
        github_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(github_frame, text="GITHUB:", font=("", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkButton(github_frame, text="Create PR", width=80, command=self.create_pr).pack(side="left", padx=3)
        ctk.CTkButton(github_frame, text="PRs", width=50, command=self.list_prs).pack(side="left", padx=3)
        ctk.CTkButton(github_frame, text="New Issue", width=80, command=self.create_issue).pack(side="left", padx=3)
        ctk.CTkButton(github_frame, text="Issues", width=60, command=self.list_issues).pack(side="left", padx=3)
        ctk.CTkButton(github_frame, text="Open Web", width=80, command=self.open_in_browser).pack(side="left", padx=3)

        # Output section
        output_header = ctk.CTkFrame(self, fg_color="transparent")
        output_header.pack(fill="x", padx=10)

        ctk.CTkLabel(output_header, text="OUTPUT:", font=("", 12, "bold")).pack(side="left")
        ctk.CTkButton(output_header, text="Clear", width=60, command=self.clear_output).pack(side="right")

        self.output_text = ctk.CTkTextbox(self, height=200, font=("Courier", 11))
        self.output_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # === WIZARD METHODS ===

    def push_wizard(self):
        if self._show_info("Push Wizard", "A step-by-step guided workflow that walks you through checking status, staging files, committing, and pushing your changes to GitHub."):
            return
        if not self.check_repo_selected():
            return
        WizardWindow(self, "Push Changes", self.repo_path, {})

    def pull_wizard(self):
        if self._show_info("Pull Wizard", "A step-by-step guided workflow that walks you through checking status and pulling the latest code from GitHub."):
            return
        if not self.check_repo_selected():
            return
        WizardWindow(self, "Pull Changes", self.repo_path, {})

    def show_help(self):
        HelpWindow(self)

    def toggle_theme(self):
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

    def toggle_info_mode(self):
        """Toggle info mode on/off. In info mode, clicking buttons shows help popups."""
        self.info_mode = not self.info_mode
        if self.info_mode:
            self.info_btn.configure(fg_color="#0077cc", hover_color="#0099ee")
            self.log_output("ⓘ Info mode ON — click any button to see what it does.")
        else:
            self.info_btn.configure(fg_color="#555555", hover_color="#777777")
            self.log_output("ⓘ Info mode OFF — buttons work normally again.")

    def _show_info(self, title: str, description: str):
        """Show a themed info popup if info mode is active. Returns True if shown."""
        if self.info_mode:
            popup = ctk.CTkToplevel(self)
            popup.title(title)
            popup.geometry("420x220")
            popup.resizable(False, False)
            popup.grab_set()

            # Center the popup on the main window
            popup.update_idletasks()
            x = self.winfo_x() + (self.winfo_width() // 2) - 210
            y = self.winfo_y() + (self.winfo_height() // 2) - 110
            popup.geometry(f"+{x}+{y}")

            # Title label
            ctk.CTkLabel(
                popup, text=f"ⓘ  {title}",
                font=("", 16, "bold")
            ).pack(pady=(18, 5), padx=20)

            # Description label
            ctk.CTkLabel(
                popup, text=description,
                font=("", 13), wraplength=370, justify="left"
            ).pack(pady=(5, 15), padx=20, fill="both", expand=True)

            # OK button
            ctk.CTkButton(
                popup, text="OK", width=100,
                command=popup.destroy
            ).pack(pady=(0, 15))

            return True
        return False

    def log_output(self, message: str):
        self.output_text.insert("end", message + "\n")
        self.output_text.see("end")

    def clear_output(self):
        self.output_text.delete("1.0", "end")

    def check_repo_selected(self) -> bool:
    
        if not self.repo_path:
            messagebox.showwarning(
                "No Repository",
                "Please click [Browse] and select a repository folder first."
            )
            return False

    
        is_repo, error_msg = git_commands.git_is_repo(self.repo_path)

        if not is_repo:
            messagebox.showerror(
                "Invalid Repository",
                error_msg or "The selected folder is not a Git repository."
            )
            return False

        
        messagebox.showinfo(
            "Repository OK",
            "You entered a valid Git repository."
        )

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
            self.log_output(f"Repository selected: {path}")
            self.log_output("Ready! Use the Wizards above or Quick Actions below.")


    def update_current_branch(self):
        if self.repo_path:
            success, branch = git_commands.git_current_branch(self.repo_path)
            if success and branch:
                self.branch_label.configure(text=f"Current Branch: {branch}")
            else:
                self.branch_label.configure(text="Current Branch: (unknown)")
        else:
            self.branch_label.configure(text="Current Branch: (none)")

    def refresh_branches(self):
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
        if self._show_info("Clone", "Downloads a copy of a remote GitHub repository to your computer. You'll need the repository URL (from GitHub's green 'Code' button) and a folder to save it in."):
            return
        dialog = ctk.CTkInputDialog(text="Enter repository URL:\n(Copy from GitHub's green 'Code' button)", title="Clone Repository")
        url = dialog.get_input()
        if not url:
            return

        dest = filedialog.askdirectory(title="Select Where to Save the Repository")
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
            self.log_output("Clone completed! Repository is now selected.")

    def status(self):
        if self._show_info("Status", "Shows the current state of your repository: which files have been modified, which are staged for commit, and which are untracked (new files Git doesn't know about yet)."):
            return
        if not self.check_repo_selected():
            return
        self.log_output("$ git status")
        success, output = git_commands.git_status(self.repo_path)
        self.log_output(output)

    def add_all(self):
        if self._show_info("Add All", "Stages ALL changed files for the next commit. This tells Git you want to include every modification, new file, and deletion in your upcoming commit."):
            return
        if not self.check_repo_selected():
            return
        self.log_output("$ git add . (staging all files)")
        success, output = git_commands.git_add(self.repo_path)
        if success:
            self.log_output("All changes staged! Next step: Click [2. Commit]")
        else:
            self.log_output(output or "Failed to stage changes.")

    def stage_files(self):
        if self._show_info("Stage Files", "Opens a window where you can pick specific files to stage for commit. Useful when you only want to commit certain changes instead of everything."):
            return
        if not self.check_repo_selected():
            return
        FileStagingWindow(self, self.repo_path, self.on_files_staged)

    def on_files_staged(self, files):
        self.log_output(f"$ git add {' '.join(files)}")
        success, output = git_commands.git_add_files(self.repo_path, files)
        if success:
            self.log_output(f"Staged {len(files)} file(s). Next step: Click [2. Commit]")
        else:
            self.log_output(output or "Failed to stage files.")

    def commit(self):
        if self._show_info("Commit", "Saves your staged changes as a snapshot (commit) in your local repository. You'll be asked to enter a message describing what you changed. Commits are local until you Push."):
            return
        if not self.check_repo_selected():
            return

        dialog = ctk.CTkInputDialog(text="Enter commit message:\n(Describe what you changed)", title="Commit")
        message = dialog.get_input()
        if not message:
            return

        self.log_output(f'$ git commit -m "{message}"')
        success, output = git_commands.git_commit(self.repo_path, message)
        self.log_output(output)
        if success:
            self.log_output("Commit created! Next step: Click [3. Push]")
        self.update_current_branch()

    def push(self):
        if self._show_info("Push", "Uploads your local commits to the remote repository on GitHub. Other team members will then be able to see and pull your changes."):
            return
        if not self.check_repo_selected():
            return
        self.log_output("$ git push")
        success, output = git_commands.git_push(self.repo_path)
        self.log_output(output)
        if success:
            self.log_output("=== SUCCESS! Your changes are now on GitHub! ===")

    def pull(self):
        if self._show_info("Pull", "Downloads the latest changes from GitHub and merges them into your local code. Use this to stay up to date with your team's work."):
            return
        if not self.check_repo_selected():
            return
        self.log_output("$ git pull")
        success, output = git_commands.git_pull(self.repo_path)
        self.log_output(output)
        if success:
            self.log_output("Pull complete! You have the latest code.")
        self.update_current_branch()
        self.refresh_branches()

    def view_history(self):
        if self._show_info("History", "Opens a window showing the recent commit history — who made each change, when, and what their commit message was."):
            return
        if not self.check_repo_selected():
            return
        CommitHistoryWindow(self, self.repo_path)

    def undo_commit(self):
        if not self.check_repo_selected():
            return
        confirm = messagebox.askyesno(
            "Undo Last Commit",
            "This will undo your last commit.\n\n"
            "Your changes will be kept in the staging area "
            "(as if you hadn't committed yet).\n\n"
            "Continue?"
        )
        if not confirm:
            self.log_output("Undo cancelled.")
            return
        self.log_output("$ git reset --soft HEAD~1")
        success, output = git_commands.git_reset_soft(self.repo_path)
        self.log_output(output)
        if success:
            self.log_output("Last commit undone! Your changes are back in the staging area.")
        self.update_current_branch()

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
        if self._show_info("Switch Branch", "Switches your working directory to a different branch. Any uncommitted changes may need to be committed or stashed first."):
            return
        if not self.repo_path or not branch:
            return
        self.log_output(f"$ git checkout {branch}")
        success, output = git_commands.git_checkout(self.repo_path, branch)
        self.log_output(output)
        self.update_current_branch()

    def new_branch(self):
        if self._show_info("New Branch", "Creates a new branch and switches to it. Branches let you work on features or fixes separately without affecting the main code."):
            return
        if not self.check_repo_selected():
            return

        dialog = ctk.CTkInputDialog(text="Enter new branch name:\n(e.g., 'my-feature' or 'bugfix')", title="New Branch")
        name = dialog.get_input()
        if not name:
            return

        self.log_output(f"$ git checkout -b {name}")
        success, output = git_commands.git_create_branch(self.repo_path, name)
        self.log_output(output)
        if success:
            self.log_output(f"Created and switched to branch: {name}")
            self.update_current_branch()
            self.refresh_branches()

    def merge_branch(self):
        if self._show_info("Merge Branch", "Combines changes from another branch into your current branch. First switch to the branch you want to merge INTO, then click Merge and enter the branch to merge FROM."):
            return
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
            text=f"You're on branch: {current}\n\nEnter branch to merge INTO {current}:\n({', '.join(branches)})",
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
        success, output = git_commands.gh_auth_status()
        if not success:
            self.log_output("GitHub CLI not authenticated.")
            self.log_output("Run 'gh auth login' in terminal to authenticate.")
            return False
        return True

    def create_pr(self):
        if self._show_info("Create PR", "Creates a Pull Request on GitHub, proposing to merge your branch's changes into another branch (usually 'main'). Team members can review and discuss before merging."):
            return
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
        if self._show_info("PRs (Pull Requests)", "Lists all currently open Pull Requests for this repository on GitHub. Shows title, author, and branch info."):
            return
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
        if self._show_info("New Issue", "Creates a new Issue on your GitHub repository. Issues are used to track bugs, feature requests, or tasks for the project."):
            return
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
        if self._show_info("Issues", "Lists all currently open Issues for this repository on GitHub. Shows title, labels, and who created each issue."):
            return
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
        if self._show_info("Open Web", "Opens the GitHub repository page in your web browser so you can view it online."):
            return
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
