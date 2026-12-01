---
name: push
description: Use when a developer wants to send Arcus tests and elements from the repo, or asks what a push would do. Works in both modes (direct pushes tests to Arcus, qi pushes tests to QI as case versions and elements to Arcus). Always runs arcus test push --dry-run first, shows the plan in plain words, and pushes only after the user says yes. Then explains every result and refusal and gives the next step. Does not write tests or run them. Never accepts as the developer.
---

# Push: send tests and elements

This skill needs Arcus CLI 0.3.0 or later. `/arcus:setup` checks the version.

A push changes what the team sees. Never push first. Show the plan, wait for a yes, push, then explain. The CLI decides what can be sent. You put its answers in words. See `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` for the modes, and `${CLAUDE_PLUGIN_ROOT}/references/states.md` for every result and reason.

Exit `2` (not signed in, expired, or a region mismatch) or no project: run `/arcus:setup`. The user signs in. You never handle a password or a token.

## 1. Mode and files

Run `arcus project mode show`. With several projects ask which one and pass `--project <folder name>` everywhere.

- `direct`: a test and an element go to Arcus.
- `qi`: an element goes to Arcus first. A test goes to QI as a new head on the working line of its case. With case versions off, it replaces the automated part of the case (see "Case versions off" below). The push also needs:
  - an issue context on this machine (`/arcus:context`), younger than the policy allows, for an issue whose session is open (a session is a sprint or an ad hoc session);
  - a local run of the file as it is now, made with `arcus test run` (`/arcus:run`). The run can pass or fail. The push sends the result to QI as evidence for the reviewer. The policy `run` field can say `optional`: then a push without a run is allowed, and the result shows `no local run`. After any edit to the file, run again.

The push goes into the session saved with the issue context. When the issue is in several sessions, the developer chooses one first: `arcus issue show <KEY> --session <id or human id>`. `arcus test push` has no `--session` option. Never choose a session for the developer.

The agent session id: `--agent-session-id <id>`, or the `ARCUS_AGENT_SESSION_ID` environment variable. QI records it on each head that the push sends. Use it only when the user or the environment gives you an id. Never invent one.

Paths: the files the user named, or the files you just changed, else no path (the whole project; files that did not change come back `unchanged`). In qi mode, `arcus test status` first shows where each file stands.

A test file needs a case in qi mode:

| The file | Flag, for the first push only |
|---|---|
| Automates a case from `arcus issue show` | `--case <id>` (one file per command). It works only when the current issue context is the story of that case: run `arcus issue show <KEY>` for that story first |
| Is a new test with no case | `--new` |
| Is new, and QI does not know the issue or has no session for it | `--new --unmapped`, and `--issue <KEY>` as a hint for the reviewer |
| Must move to another case (a duplicate warning names it) | `--rebind <id>` (one file) |

After the first push, `arcus.lock` binds the file. Push it again with no flag. Ask the user before `--new`: a new case is something the reviewer did not ask for.

## 2. Dry run, always

```
arcus test push --dry-run --json [flags] [paths] --project <name>
```

Nothing is sent or written. It does read QI and Arcus, so it needs the sign-in. The exit code is `1` when any file is refused, conflicts or fails. All checks that stop a real push run here too, so a refusal here is a refusal there.

- direct: JSON has `destination` (`project` and `folder`, each an `id` and a `name`, the name `null` when Arcus would not give it; `region`; `arcusUrl`) and `files[]`. Each file has `result`, `message`, `diagnostics` and for a test a `plan` (`keep`, `edit`, `new`, `remove`, `move`). Read each file's `result`. Do not read `summary`: it counts only the offline findings.
- qi: the JSON has the Arcus part (`files[]`, for elements) and `cases` with `issue`, `build` and `files[]`. Each case file is `would_push` (with its base), `would_create`, `unchanged`, `skipped` or `refused` (with `reason`, `message` and `next`). With case versions off, `versioning: "off"` is also present. `build` is the last git commit of the repo, so commit your work before a push, or QI sees an older build.

## 3. Show the plan, in words

Begin with where the tests go:

- direct: `This goes to the Arcus project "<project>", in the folder "<folder>", at <arcusUrl>.` A name that is `null`: give the id and say Arcus did not give the name.
- qi: `Tests go to QI, as new versions of these cases, under issue <KEY>, in session <type, title, human id>. Elements go to the Arcus project "<project>".` Say that a reviewer accepts in QI, so nothing joins the accepted suite yet.
- qi with case versions off: `Tests go to QI under issue <KEY>. Each push replaces the automated part of the case. There is no version number, no conflict check and no history. The manual steps stay.` Say that a teammate's earlier push is replaced.

Then one line per file. Direct: `created` is a new Arcus test with N steps; `updated` changes N steps (steps changed in Arcus are merged into the file: `fromArcus`); `renamed` changes the title for everyone; `conflict` and `refused` are not sent (give the reason); `missing` is skipped. Qi: `would_push` adds a head to case <label>; `would_create` makes a new case (say `unmapped` when it has no issue: a reviewer must link it before it can be accepted); `refused` gives the reason and `next`. Call out: how many new cases or tests, any rename, and a changed element with how many tests use it (its whole locator list is replaced for all of them).

## 4. Ask

- If a file in a qi push has no run on this machine as it is now, the dry run says `run_required`: offer `/arcus:run`. Only with an `optional` policy is a qi push allowed with no run: the dry run, the result and `arcus test status` then show `no local run`. It is not a pass. In a direct project, say once that the file was not run, and offer a run. Do not hold a direct push back for it.
- The plan shows, for each file, the run it uses: its platform (and, on Android, the device) and its result. The gate takes the newest matching run of any platform, so an Android run can be the evidence for a test that also runs on web. Say the platform to the user.
- A failed run counts as a run. If the last run failed, say so: the push would send the file with a failed result. Ask if the user still wants it. A failure caused by the app is a finding, not a reason to change the test.
- Ask for a clear yes to push exactly this, to that destination. A past yes does not carry over.
- Refused or conflicting files: do not push them. Say which and why, and offer the fix. To send the clean files now, push with their paths only.

## 5. Push

```
arcus test push --json [flags] [paths] --project <name>
```

Compare the result with the plan and report any difference. Say where it went, in the past tense, with the same words as the plan.

- direct: `Pushed to the Arcus project "<project>", folder "<folder>".` Never say only "pushed". Always give the `url` of each pushed test as a link. A CLI with no `url` gives none: then say to open `arcusUrl`, the project, the folder, and look for the title. Never build a link yourself. A new test is in the folder shown. An updated test stays where it was.
- qi: for each file `pushed` (`base -> revision`), `created` (the new case id; a `warning` may name a likely duplicate: show it and the `--rebind` it offers), `unchanged` (the file equals its head: nothing was sent). The text line reads `(vN, pending review)`: say the head is **pending review**. Show `took the suggested steps` when it appears. The files do not change, but `arcus.lock` does: tell the user to commit it with the tests.
- qi with case versions off: `pushed` means QI now holds the file as the automated part of the case. There is no `vN` and no `pending review`: do not say them. `unchanged` means QI already holds this test, build and run.

A push that stops half way is safe to run again. Do not use `--accept`, and do not run `arcus test accept`, unless the user asks for it. Accept happens in QI, by a reviewer.

## 6. After the push

- direct: the CLI rewrites each pushed file to Arcus's text. Tell the user to read `git diff`. Server lines (`serverProblems`, `serverWarning`) never undo a push: read them out and offer `/arcus:author`.
- qi: next is review in QI. The user can check with `/arcus:sync` (`arcus test status`). Then `rework` means change, run and push again.
- qi with case versions off: status cannot show a QA decision on a version. It shows `pushed`, and `accepted` or `rejected` when QI reports them.

## Failures to explain

| You see | Tell the user |
|---|---|
| `run_required` | The policy needs a run of the file as it is. Run it (`/arcus:run`), then push |
| `head_moved` | The case moved in QI. Pull (`/arcus:sync`), then push. Run again before the push when the policy needs it, or when you judge that the merge can affect the test |
| `versions_turned_on` | QI turned case versions on after this file was pushed. The file has no base. `arcus test pull <path>`, then push |
| `check_failed`, direct `refused` with diagnostics | The offline check failed. `/arcus:author` fixes it |
| `unbound` | No case yet. Say which flag fits (`--case`, `--new`) and ask |
| `ambiguous_case` (`case … is not under <KEY>`) | The issue context on this machine is another story than the story of that case. Run `arcus issue show <KEY>` for the right story, then push again with the same `--case` |
| `element_not_pushed` | Push the element first, or fix why it failed |
| direct `refused: A test named "…" already exists` | Another test has that title. Pick another |
| direct `conflict` | The same step changed in Arcus and in the file. Undo the local edit to it, or make the file equal Arcus's text. Delete the base in `.arcus/base/` only if the user says to |
| `failed` | An unexpected error. Report it as it is. A rerun is safe |
| Whole-run error, exit `3` | Closed session, stale or missing context, `versioning_changing`, a QI flag in a direct project, or a lock that does not fit the mode. Give the message and its `remediation` |
| `QI refused: session_required` | The issue is in several sessions and none is chosen. The developer chooses: `arcus issue show <KEY> --session <id or human id>`. Then push again |
| `QI refused: session_not_found` | QI has no such session for the issue. `arcus issue show <KEY>` lists the sessions. The developer chooses one. Push again |
| `QI refused: session_closed` | The chosen ad hoc session is closed and takes no new versions. The developer chooses an open session, or the new tests go with `--new --unmapped` |
| `versioning_changing` (exit `3`) | QI is changing how it stores case versions. Nothing was sent or changed. Try again later |
| `QI refused: …` | Use the table in `states.md` |

Automation turned off in Arcus is for a project admin. Never change project settings.

## Case versions off

Some accounts keep no versions of a case. Answers then say `versioning: "off"`. This is a normal working mode, not an error. Push works, for a bound file and for a new case with `--new`. A push replaces the automated part of the case. The manual steps stay. There is no version number, no base, no conflict check and no history. The last push wins. Say this before the yes.

## Test data from a file

`arcus project datasets upload <name> --file <path>` replaces the rows of the project's dataset `<name>` with the file, and creates the dataset when there is none. It is not a push of tests and does not use the sign-in: it reads an account API key from the `ARCUS_API_KEY` environment variable. Never put the key in the command, and never ask the user to paste it into the chat or a file. If it is not set, the user sets it in their own shell or pipeline secrets. Your CLI may not have the command yet: `arcus help --json` says. Replacing rows changes what every later run reads, so ask before you run it. Exit `1` with `DS_SCHEMA_MISMATCH` means the file's columns differ from the dataset's. When Arcus names them, the refusal lists the dataset's columns the file lacks (`missing`) and the file's columns the dataset lacks (`added`); when both lists are empty, compare the file's header with the dataset's columns. The user decides which side changes. It usually runs as a pipeline step, before the runs that read the dataset.

## Never

- Push without a dry run and a yes for this push, or read `summary` as the outcome.
- Get past a refusal by editing `arcus.lock` or `.arcus/`, or by renaming files.
- Add `--new` or `--unmapped` on your own.
- Use `--accept`, or run `arcus test accept`, unless the user asks for it.
- Choose a session for the developer.
- Sign in, delete anything, or change project settings.
