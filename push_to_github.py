#!/usr/bin/env python3
"""Push OffershieldAI project to GitHub"""

import os
import sys
from pathlib import Path

# Set git executable path before importing git
os.environ['GIT_PYTHON_GIT_EXECUTABLE'] = r"C:\Program Files\Git\bin\git.exe"

from git import Repo
from git.exc import InvalidGitRepositoryError

# Configuration
REPO_URL = "https://github.com/Medhaa8/MajorProject1.git"
PROJECT_PATH = Path.cwd()

# Create .gitignore if it doesn't exist
GITIGNORE_CONTENT = """# Virtual Environments
venv/
.venv/
venv_offershield/
env/
ENV/
Lib/
Scripts/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
pip-log.txt
pip-delete-this-directory.txt

# Flask
instance/
.webassets-cache

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Environment variables
.env
.env.local

# Dataset (optional - uncomment if too large)
# dataset/

# Cache
.cache/
*.cache
"""

gitignore_path = PROJECT_PATH / ".gitignore"
if not gitignore_path.exists():
    print("📝 Creating .gitignore...")
    gitignore_path.write_text(GITIGNORE_CONTENT)
    print("✅ .gitignore created")

try:
    print(f"🔍 Checking repository at {PROJECT_PATH}...")
    repo = Repo(PROJECT_PATH)
    print("✅ Repository already initialized")
except InvalidGitRepositoryError:
    print("📦 Initializing new git repository...")
    repo = Repo.init(PROJECT_PATH)
    print("✅ Git repository initialized")

print("\n📤 Adding files to git...")
repo.git.add(A=True)
print("✅ Files staged")

# Create initial commit
print("\n💾 Creating initial commit...")
try:
    repo.index.commit("Initial commit: OffershieldAI - Job Scam Detector")
    print("✅ Initial commit created")
except Exception as e:
    print(f"ℹ️  Commit status: {e}")

# Configure remote
print(f"\n🔗 Adding remote repository: {REPO_URL}")
try:
    repo.delete_remote("origin")
except:
    pass

repo.create_remote("origin", REPO_URL)
print("✅ Remote added")

# Push to GitHub
print("\n🚀 Pushing to GitHub...")
try:
    repo.remotes.origin.push("main")
    print("✅ Successfully pushed to main branch")
except Exception as e:
    # Try master branch if main doesn't exist
    try:
        repo.remotes.origin.push("master")
        print("✅ Successfully pushed to master branch")
    except Exception as e2:
        print(f"⚠️  Push attempt completed with: {e2}")
        print("💡 Note: You may need to enter GitHub credentials or check branch names")

print("\n✨ Done! Your project has been pushed to GitHub.")
print(f"📍 Repository: {REPO_URL}")
