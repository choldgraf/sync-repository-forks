# Sync the `main` branch of all repositories I've forked

This is a little helper repository to make sure that the `main` branch of all of my forks is in sync with their source repository.

## What it does

Below "my repository" is the one on `choldgraf/` and "remote repository" is the original one I've forked.

- A GitHub Workflow runs every 3 hours and executes `scripts/sync_forks.py`.
- It loops through all repositoris that meet these conditions:
  - I'm the owner of them
  - They've been updated in the two years (my version)
  - The trunk branch (`main` or `master` depending on the repo) of the remote repository has been updated since I last synchronized them
  - The trunk branch of my version has no commits that the remote branch does not have.
- The script runs `gh repo sync` on each repository that matches the above so that the trunk branch is synced with the parent.
- The workflow provides `GH_TOKEN` (from repository secrets) so the script has permission to call the GitHub API and sync branches.
