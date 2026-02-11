import unittest
import git_commands
import os
from unittest.mock import patch

class TestGitCommands(unittest.TestCase):

    def test_invalid_repo_path(self):
        """Should fail for non-existent path"""
        fake_path = "C:/this/path/does/not/exist"
        is_repo, error = git_commands.git_is_repo(fake_path)
        self.assertFalse(is_repo)

    def test_git_status_invalid_repo(self):
        """git status should fail outside repo"""
        fake_path = os.getcwd()  # assuming current dir is NOT a git repo
        success, output = git_commands.git_status("C:/invalid/path")
        self.assertFalse(success)

    def test_git_add_no_files(self):
        """git_add_files should fail with empty list"""
        success, output = git_commands.git_add_files("some/path", [])
        self.assertFalse(success)
        self.assertEqual(output, "No files to stage")


class TestRunGitCommand(unittest.TestCase):

    @patch("git_commands.subprocess.run")
    def test_git_command_failure(self, mock_run):
        """Simulate git returning non-zero exit code"""

        class MockResult:
            returncode = 1
            stdout = ""
            stderr = "fatal: not a git repository"

        mock_run.return_value = MockResult()

        success, output = git_commands.run_git_command(["status"])
        self.assertFalse(success)
        self.assertIn("fatal", output)

    @patch("git_commands.subprocess.run")
    def test_git_command_exception(self, mock_run):
        """Simulate subprocess crashing"""

        mock_run.side_effect = Exception("Subprocess crashed")

        success, output = git_commands.run_git_command(["status"])
        self.assertFalse(success)
        self.assertEqual(output, "Subprocess crashed")

if __name__ == "__main__":
    unittest.main()
