import os
import shutil
import subprocess
import tempfile
from typing import Tuple

class GitService:
    @staticmethod
    def clone_repo(clone_url: str, branch: str = "main") -> Tuple[str, str]:
        """
        Clones a repository to a temporary directory.
        Returns a tuple: (temp_dir_path, latest_commit_sha)
        """
        temp_dir = tempfile.mkdtemp(prefix="agentshield_scan_")
        try:
            # Clone repo
            # We use depth=1 for faster scan if default branch is specified
            cmd = ["git", "clone", "--depth", "1", "--branch", branch, clone_url, temp_dir]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)

            # Fetch latest commit SHA
            sha_cmd = ["git", "-C", temp_dir, "rev-parse", "HEAD"]
            sha_result = subprocess.run(sha_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            commit_sha = sha_result.stdout.strip()

            return temp_dir, commit_sha
        except Exception as e:
            # Clean up temp_dir if clone fails
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            raise RuntimeError(f"Failed to clone repository {clone_url} on branch {branch}: {str(e)}")

    @staticmethod
    def cleanup_repo(dir_path: str):
        """Removes the cloned repository directory."""
        if os.path.exists(dir_path):
            shutil.rmtree(dir_path, ignore_errors=True)
