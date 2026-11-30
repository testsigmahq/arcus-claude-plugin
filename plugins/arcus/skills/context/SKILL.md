---
name: context
description: Use when a developer starts work on an issue in a qi-mode project ("pick up CW-412", "what tests does this issue need"), or wants the manual steps of one QI case, or QI sent a case back for rework or a suggestion. Reads the issue, its cases and the policy from QI, and plans which tests to write or change. Writes no files. Not for direct-mode projects, and not for writing the test (use author).
---

# Context: ask QI what the issue expects

This skill needs Arcus CLI 0.3.0 or later. `/arcus:setup` checks the version.

In qi mode, QI holds the issue, the cases it made from the acceptance criteria, the review state of each case, and the policy. You ask QI first and automate its cases. You do not invent what to test. See `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`.

If the project is in direct mode, `arcus issue show` and `arcus case show` stop with exit `3`. Say that context is a QI command, offer `/arcus:mode`, or go on with `/arcus:author`. If the CLI is missing or you are not signed in (exit `2`), run `/arcus:setup`.

## 1. Which issue

The user gives the issue key. If they did not, ask. If the branch name holds a key, offer it and ask. A wrong issue puts every push under the wrong issue, so never guess it.

## 2. Read the issue

```
arcus issue show <KEY> --json
```

`arcus issue show` gives no manual steps. They come from `arcus case show <id>` (step 3).

Read: `issue`, `session` and `sessionClosed`, `acceptanceCriteria`, `policy` (`run`, `contextMaxAgeHours`, `sprintClose`), `cases[]` and `related[]`, and `next`. Each case has `id`, `label`, `title`, `file` (null means no test file yet), `review`, `accepted`, `comments` and `suggestion`. In an ad hoc session a case also has `issueMatch`. The answer is saved in `.arcus/`. Never edit it.

Tell the user where QI holds the issue: the session. A session is a sprint or an ad hoc session. Give its type (`sprint` or `adhoc`), title, human id and status.

### Several sessions

An issue can be in several sessions. Then `session` is null, `sessionRequired` is true, and `sessions[]` lists them (`id`, `type`, `title`, `humanId`, `status`, `closed`, `caseCount`). Nothing is saved yet. Show the list. The **developer** chooses. Never choose a session for the developer, even when one looks right. Then run the command again:

```
arcus issue show <KEY> --session <id or human id> --json
```

QI saves the choice with the issue context. Push, verify and status use it. To change it, run the command again with another `--session`.

### An ad hoc session

Each case has `issueMatch`: `this_issue`, `other_issue` or `unknown`. Say it for each case. Count only `this_issue` and `unknown` cases as what the issue expects. Name the `other_issue` cases, and say that they do not count. An ad hoc session may hold no tracker issue. Then `issue.id` and `issue.title` are null.

Say in plain words, per case:

| What you see | Plan |
|---|---|
| `file` is null | A test to write. First push binds it with `--case <id>` |
| `review: REWORK` | Read the comments, change the file, run, push |
| `suggestion` | The story changed. Read the suggested steps, change the file, run, read the context again, push |
| `REJECTED` | Not yours to redo. Show the reason. See `/arcus:sync` |
| Accepted, no change | Nothing to do |
| `linked, primary story <KEY>` (`primary: false`, `primaryIssueKey`) | The case belongs to another story. It may already have a file and be accepted. Check `file` and `accepted` first. To push to it, read the context of its own story |

Also tell the user: the session is closed (QI takes no new versions: see below), the policy needs a run before a push (`run: required`), and the context goes stale after `contextMaxAgeHours` (a push refuses then: read it again). Case versions can be off for the account (`versioning: "off"`). This is a normal mode. See "Case versions off" in `${CLAUDE_PLUGIN_ROOT}/references/workflow.md`. `related[]` are cases of linked issues. A fix that extends one goes on its line with `--case`. No cases at all: the user decides if a new case is wanted (`arcus test push <path> --new`).

## 3. Read the steps of one case

```
arcus case show <id> --json
```

It gives `steps` (plain text), and `suggestion` with `steps` and `changes` when the story changed. The test must cover every step. Hand these steps to `/arcus:author`.

## Refusals

| You see | Say and do |
|---|---|
| `issue_not_found` | Check the key and the project. For a new issue the user may push unmapped (`/arcus:push`) |
| `no_sprint` | The issue is not in a session. Same: unmapped |
| `session_required` | The issue is in several sessions. The developer chooses one: `arcus issue show <KEY> --session <id or human id>` |
| `session_not_found` | QI has no such session for the issue. `arcus issue show <KEY>` lists the sessions. The developer chooses again |
| `session_closed` | The chosen ad hoc session is closed. The developer chooses an open session, or the new tests go unmapped |
| `sessionClosed` or `sprint_closed` | The session is closed and QI takes no new versions. Read the context of an issue in an open session that links to it |
| `versioning_changing` | QI is changing how it stores case versions. Nothing changed. Try again later |
| `policy_forbids` | The Arcus role is too low. Ask a project admin |

## Hand over

Name the first case to automate and hand over to `/arcus:author`. To check a whole issue at the end, use `/arcus:verify`. This skill writes no files and sends nothing.
