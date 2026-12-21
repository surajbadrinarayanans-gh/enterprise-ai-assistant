# Interview prep, Day 1: Git workflow and collaboration

Covered in session: branch flow (`feat/*` -> `develop` -> `main`), pull requests and reviews, squash merge, `fetch` vs `pull`, merge conflicts, rebase, undoing commits.

## Questions with model answers

**1. How do you start a new feature branch and push it?**
```
git switch develop
git pull
git switch -c feat/healthz-endpoint
git add <files>
git commit -m "feat: add healthz endpoint"
git push -u origin feat/healthz-endpoint
```
`-u` links the local branch to the remote one, so later `git push` and `git pull` need no arguments. Always pull before branching so you start from the latest `develop`.

**2. You must switch branches but have unfinished work. What do you do?**
`git stash` saves the changes and cleans the working tree. `git stash pop` brings them back. Use `git stash -u` to include untracked files, and `git stash list` to see what is saved.

**3. What does a squash merge do, and why use it?**
It combines all commits of a PR into one commit on the target branch. History stays short and readable (one commit per feature), and reverting a feature is one `git revert`. The trade-off is that the individual commits of the branch are not kept on `develop`. From the CLI it is `git merge --squash <branch>` followed by `git commit`, because `--squash` does not commit by itself. The branch then shows as unmerged, so delete it with `git branch -D`.

**4. You committed a secret. What now?**
- Not pushed: `git reset --soft HEAD~1` undoes the commit and keeps your changes staged. Remove the secret from the file, then commit again.
- Already pushed: treat the secret as leaked. **Revoke or rotate the key first.** That is the real fix. Then remove it from history (`git filter-repo` or BFG) and force push with `--force-with-lease`. Deleting it in a new commit does not help, because it is still in history.
- Prevention: `.gitignore` for `.env`, a committed `.env.example`, and gitleaks in CI.

**5. What do the conflict markers mean and how do you resolve a conflict?**
```
<<<<<<< HEAD
your side (the branch you are on)
=======
their side (the incoming branch)
>>>>>>> other-branch
```
A conflict happens when both branches changed the same lines after they split. Steps: open the file, choose or combine the right content, delete the three marker lines, `git add <file>`, then `git commit` (or `git rebase --continue` during a rebase). `git merge --abort` or `git rebase --abort` cancels everything.

**6. Merge vs rebase?**
- `git merge` joins two branches with a merge commit. History is kept as it happened and is safe on shared branches.
- `git rebase` replays your commits on top of another branch, giving a straight line of history. It rewrites commits, so never rebase a branch other people already pulled.
- Rule of thumb: rebase your own local feature branch before opening a PR, merge (or squash merge) when integrating into shared branches.

**7. `git fetch` vs `git pull`?**
`fetch` only downloads new commits and updates `origin/develop` (your snapshot of the remote). `pull` is `fetch` plus `merge`, so it also moves your local branch. If `git log` does not show new commits after a fetch, use `git log origin/develop` or run `git pull`.

**8. Why can a PR show no conflict even though two branches look different?**
A conflict needs both branches to change the same lines after the common ancestor. If the feature branch was cut from the latest `develop` and only the feature branch changed the line, git just takes that change (a fast-forward). Check the split point with `git merge-base <a> <b>`.

## Quick command table
| Need | Command |
|---|---|
| See remote changes without merging | `git fetch`, then `git log origin/develop` |
| Undo last commit, keep changes | `git reset --soft HEAD~1` |
| Combine last 3 commits | `git reset --soft HEAD~3`, then `git commit` |
| Save work temporarily | `git stash`, `git stash pop` |
| Find where branches split | `git merge-base A B` |
| Safer force push | `git push --force-with-lease` |
| Cancel a bad merge or rebase | `git merge --abort`, `git rebase --abort` |

## STAR story prompt
Think of a time something went wrong in a shared codebase or deployment (a bad merge, a wrong config, a leaked key, a failed release). Write it as:
- **Situation:** what the team was doing.
- **Task:** what you were responsible for.
- **Action:** the exact steps you took and why.
- **Result:** the outcome, and what process you changed so it does not happen again (branch protection, code owners, CI checks, approval step).

Your approval-gated CI/CD pipeline work fits here too. This project's PR + code owner review + CI flow is the same idea.

## Day 1 self-check
Could you do these without notes? Write your score here: ___ / 8.
