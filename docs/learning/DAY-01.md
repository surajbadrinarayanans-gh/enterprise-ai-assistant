# Day 1: Git flow, PRs and a git skills check (30 mins) Changed here (2)

Who: both of you. Time: 10:00-10:30 pm.
Goal: by the end you have merged your first PR together and answered the git questions without looking things up.

## Agenda = This is a line in merge-conflict

| Time | Step | Who |
|---|---|---|
| 10:00-10:05 | Setup check: Sree accepted the invite, both can `git clone` and `git pull` the repo | both |
| 10:05-10:12 | Learn: the branch flow and what a PR, review and squash merge are (Claude explains) | both |
| 10:12-10:20 | Do: open the PR `develop` -> `main`. Sree reviews and approves, you merge with "Squash and merge" | you open, Sree reviews |
| 10:20-10:27 | Skills check: the 6 questions below. Answer from memory, then compare with Claude's answers | both, separately first |
| 10:27-10:30 | Claude writes the interview doc for today and the next-day list | Claude |

## Skills check (6 questions)

Rules: no googling, no notes. Each of you writes your answers in a text file or on paper first. Then you compare.
Write the exact command where a question asks for one.

1. You are on `develop`. What is the exact command sequence to start a new branch called `feat/healthz-endpoint`, make a commit, and push it for the first time?
2. You ran `git status` and see a file changed that you do not want to commit yet, but you must switch branches right now. Which command saves your work temporarily, and which brings it back?
3. Your PR has 5 messy commits ("wip", "fix", "fix2"...). What does a squash merge do with them, and why does this project use it?
4. You committed a secret (an API key) by mistake, but have NOT pushed. Which command undoes the commit and keeps your file changes? Then: what must you do if you HAD pushed it?
5. `git pull` reports a merge conflict in `README.md`. What do the `<<<<<<<`, `=======` and `>>>>>>>` lines mean, and what are the steps to finish?
6. What is the difference between `git merge` and `git rebase`, and when would you pick each? (One sentence each is enough.)

Scoring: 1 point per question, half a point if you were close. 5 or more is solid. Anything under 4 comes back as tomorrow's first 5 minutes.

## Afterwards

Claude creates `docs/interview-prep/day-01.md` from today's session: the concepts, the questions above with model answers, and one STAR-style story prompt.
