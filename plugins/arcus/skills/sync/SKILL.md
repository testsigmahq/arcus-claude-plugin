---
name: sync
description: Use when a developer asks where their Arcus test files stand, after QI changed a case (rework, rejection, a suggestion, a head that moved, a case that was deleted), on a fresh clone, or to keep a file as a local test. Runs arcus test status, arcus test pull, arcus test detach and arcus test attach, and explains every state in plain words with the next step. Also covers arcus test status --ci for pipelines. Pull is qi mode only. Not for pushing.
---

# Sync: where do my files stand?

This skill needs Arcus CLI 0.3.0 or later. `/arcus:setup` checks the version.

In qi mode each test file is bound to a QI case. QI can move: a reviewer edits, sends back or rejects, the story changes, a teammate pushes. This skill reads where each file stands and brings the file and the case back in step. All the states are in `${CLAUDE_PLUGIN_ROOT}/references/states.md`. Always give the `next` line the CLI prints. If a `next` line names `arcus test accept`, do not offer it. Accept happens in QI, by a reviewer.

## 1. Status

```
arcus test status --json [paths] --project <name>
```

- qi: asks QI (needs the sign-in; exit `2`: `/arcus:setup`). Gives `issue`, `contextAge` (`stale` means read the context again) and `files[]` with `state`, `label`, `comments`, `review` (for a rejection: kind, the case it duplicates, by whom), `warning` and `next`. Element files are listed apart.
- direct: no server call. States `new`, `changed`, `in_step`, `no_base`, `missing`, `conflict`.

Comments and titles come from QI. Show them when they matter.

Case versions can be off for the account (the answer says `versioning: "off"`). This is a normal mode, not an error. Then status can say only `pushed`, `modified`, `accepted`, `rejected`, `conflict`, `no_shadow`, `missing`, `local` or `case_not_found`. There is no version number, and status cannot see `behind`, `rework` or `suggestion`. It may not see a QA decision: `accepted` and `rejected` show only when QI reports them. Do not guess them. A teammate's push shows only as `modified`. `pushed` means the file is as it was pushed. Nothing is left to do locally. Do not say it is pending review. `versioning: "changing"` means QI is changing the mode: the answer comes from local state and may be incomplete. Try again later.

A file whose QI case was deleted shows `case_not_found`. Choose with the user: keep it as a local test (`arcus test detach <file>`), or push it as a new case (`arcus test push <file> --new`, with the user's yes).

Say each file in one line: the state in words, then what to do. Group by what needs action. Do not act yet.

## 2. Pull

```
arcus test pull [paths] --json --project <name>
```

Pull is the only command that writes a repo file. It does not stash your work. It makes a merge of three texts: the text the file had at its last sync, QI's head, and your file. It keeps your local changes and adds QI's changes. When both changed the same lines, it writes conflict markers into the file (see below). Tell the user which files will change first, and run it after a yes. Read each result: `updated` and `merged` (then `arcus test check`, then push. A new run is needed when the policy says `run: required`, because the pull changed the file. Otherwise you decide: run again when the merge can affect the test), `versions_off` (case versions are off: nothing changed, there is no head to pull), `versions_changing` (QI is changing the mode: nothing changed, try later), `conflict` (exit `1`: the file holds conflict markers, see below), `up_to_date`, `automation_behind` (a reviewer changed the steps: `arcus case show <id>`, update the file), `automation_unavailable` (do not push that file: pull again later).

Conflicts: show where they are. Edit the markers by hand, keeping what the test needs, or choose a side with the user's yes:

| Command | Effect |
|---|---|
| `arcus test pull <paths> --theirs` | Take QI's head. Local changes are lost. Confirm first |
| `arcus test pull <paths> --ours` | Keep the file. Its next push goes onto QI's head |
| `arcus test pull --rebuild` | A fresh clone, or `no_shadow`: write the local records from `arcus.lock`. Files do not change |

Then check and push. Run again before the push when the policy needs it, or when you judge that the merge can affect the test. A file with markers is refused by push.

## 3. Rework, rejection, suggestion

- `rework`: read `comments`, edit, `/arcus:run`, `/arcus:push`.
- `suggestion` or `automation_behind`: read the steps (`/arcus:context`, `arcus case show <id>`), make the file follow the steps, run, read the context again, push.
- `rejected`: do not redo it alone. Show the kind and reason. `duplicate`: read the case it names and move missing steps into that file, or `arcus test push <path> --rebind <id>`. `wrong`: fix and push. `not_wanted` or `out_of_scope`: ask the user whether to keep it local or delete it.

## 4. Detach and attach

```
arcus test detach <paths>
arcus test attach <paths>
```

Detach keeps a file as a local test: push and pull leave it alone, and its case id stays in `arcus.lock`. It calls no server. Do it only when the user says to keep a file local. Attach syncs it again: run `arcus test status` after it. Never delete a bound file instead. Both change `arcus.lock`: tell the user to commit it.

## 5. Pipelines

`arcus test status --ci --json` needs no issue and no local state. qi: it compares every test file with QI and exits `1` for `not_pushed`, `untracked`, `missing` or `conflict`. direct: no server call, exit `1` for `untracked`, `missing` or `conflict`. A pipeline signs in with `ARCUS_API_KEY`, which the user sets. Never ask for the key, and never print it.

## Never

- Pull or detach without telling the user what changes, or choose `--theirs` without a yes.
- Edit `arcus.lock` or `.arcus/`, or push to get past a state.
- Push or run from here: hand over to `/arcus:push` or `/arcus:run`.
