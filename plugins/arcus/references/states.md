# States, results, refusal reasons and exit codes

The CLI puts a `next` line on every state and every refusal. That line is the authority. This list helps you explain it in plain words. If the CLI says something else, trust the CLI.

## Exit codes (all commands)

| Exit | Means |
|---|---|
| `0` | Done |
| `1` | A file was refused, failed, conflicted or did not pass. Or QI or Arcus refused. Or the network failed. Read the JSON. A report has `ok: false` |
| `2` | Not signed in, the sign-in expired, or the project region differs from the signed-in region. Failure code `AUTH` |
| `3` | Wrong use or wrong setup: a QI command in a direct project, no context, a stale context, a closed session, `versioning_changing` (QI is changing how it stores case versions: try again later), a lock that does not fit the mode, a bad flag, a missing tool. A wrong command line (bare entity, unknown command, missing argument, unknown option) has the failure code `USAGE`. Other setup problems have `VALIDATION`. stdout is empty. stderr is one JSON object with `ok: false`, `code`, `exitCode`, `message` and `remediation` |
| `4` | The command needs approval and says the command to run again with `--yes`. Failure code `CONFIRMATION`. The CLI does not use it today |

The same object and the codes are in `${CLAUDE_PLUGIN_ROOT}/references/commands.md`.

## `arcus test status`, qi mode: one state per file

| State | Means | Do |
|---|---|---|
| `pending` | In step with its head. QI has not decided | Nothing. Wait for review |
| `pushed` | Case versions are off. The file is as it was pushed. There is no version and no review state to show | Nothing. Do not say it is pending review |
| `accepted` | The head is the accepted version in Arcus | Nothing |
| `modified` | The file changed after its last push | Run it, then push |
| `behind` | The case moved in QI. The file has no local change | `arcus test pull <path>` |
| `diverged` | The case moved and the file has local changes | `arcus test pull <path>`: it merges |
| `conflict` | The file holds conflict markers from a pull | Resolve the markers, then check, run, push |
| `rework` | A reviewer asked for changes. Comments are in the answer | Read them, edit, run, push |
| `rejected` | A reviewer rejected the head. A kind and a reason come with it | See the kinds below |
| `suggestion` | The story changed. QI suggests new steps | `arcus case show <id>`, update the file, run, read the context again, push |
| `automation_behind` | A reviewer changed the manual steps after this automation | Read the steps, update the file, run, push |
| `unmapped` | The case has no issue yet. Push works. A reviewer cannot accept it | A reviewer links it to an issue in QI |
| `changed_after_accept` | A newer head waits after an accept | A reviewer accepts again in QI |
| `no_shadow` | This machine has no local record of the file | `arcus test pull --rebuild` |
| `missing` | The file is gone | Restore it, or remove its line by `arcus test detach` |
| `local` | Detached: a local test | `arcus test attach <path>` to sync it again |
| `case_not_found` | QI has no live case for this file: it was deleted, or the id is wrong | `arcus test detach <path>` to keep it as a local test, or `arcus test push <path> --new` to push it as a new case |

With case versions off (the answer says `versioning: "off"`), status has only: `pushed`, `modified`, `accepted` and `rejected` (only when QI reports them), `conflict`, `no_shadow`, `missing`, `local` and `case_not_found`. It cannot see a QA decision on a version. It cannot tell `behind`, `diverged`, `rework`, `suggestion`, `automation_behind` or a version number. While QI changes the mode, the answer says `versioning: "changing"` and comes from local state.

The `next` line of the CLI may name `arcus test accept` (for `pushed` or `changed_after_accept`). Do not offer it. Accept happens in QI, by a reviewer.


Rejection kinds: `duplicate` (names the case that already covers it: read it, move missing steps there, or push onto it with `--rebind`), `wrong` (fix and push), `not_wanted` and `out_of_scope` (ask the developer: detach the file or delete it). Do not push a rejected file again without the user's say.

## `arcus test status`, direct mode

`new` (never pushed), `changed`, `in_step`, `no_base` (a fresh clone: the push compares with Arcus), `missing`, `conflict`. No server call.

## `arcus test status --ci`

Exit `1` when a file is in a failing state.

| Mode | Failing states | Other states |
|---|---|---|
| qi | `not_pushed`, `untracked`, `missing`, `conflict` | `in_step`, `behind`, `rejected`, `local`, `case_not_found`, `unchecked` |
| direct | `untracked`, `missing`, `conflict` | `tracked` |

## `arcus test push`, qi mode: result per test file

| Result | Means |
|---|---|
| `would_push`, `would_create` | Dry run only. This is what a push will do |
| `pushed` | A new head on the case. Shows `base -> revision`. With case versions off: the automated part of the case was replaced, with no version |
| `created` | A new case. `mapped: false` means it is in the unmapped cases. A `warning` may name a likely duplicate |
| `unchanged` | The file equals its head. Nothing was sent. The text line of a push shows `(vN, pending review)` for a sent head |
| `skipped` (`local_only`) | The file is detached |
| `refused` | Not sent. See the reasons below |

Refusal reasons: `run_required` (policy needs a run of the file as it is now: run it, push again), `head_moved` (`arcus test pull`, then push. Run again before the push when the policy needs it, or when you judge that the merge can affect the test), `check_failed` (`arcus test check <path>`), `unbound` (give `--case <id>` or `--new`), `ambiguous_case` (`case … is not under <KEY>`: the issue context is not the story of that case. Run `arcus issue show` for the right story, then push again), `element_not_pushed` (push the element first, or fix it), `already_bound` (the file has a case: push without `--new`), `conflict` (markers in the file), `versions_turned_on` (QI turned case versions on after the file was pushed: `arcus test pull <path>`, then push).

Errors that stop the whole push (exit `3` unless noted): no context on this machine; a context older than the policy allows; a closed session; `versioning_changing`; a flag that needs `qi` mode in a direct project; region mismatch (exit `2`).

## `arcus test push`, direct mode: result per file

`created`, `updated`, `renamed`, `unchanged`, `refused`, `conflict`, `missing`, `failed`. Each has a message. A `conflict` means the same step changed in Arcus and in the file. A `refused` file is not sent.

## QI refusal codes (`QI refused: <code>`)

| Code | Say and do |
|---|---|
| `versioning_changing` (exit `3`) | QI is changing how it stores case versions. Nothing was sent or changed. Try again later |
| `versioning_off` | Case versions are off for this call. This is a normal mode: push, status and pull work with it. Run the command again. Report it if it stays |
| `issue_not_found` | Check the key and the project. For a new issue: `--new --unmapped` |
| `no_sprint` | The issue is not in a session. Push new tests with `--new --unmapped` |
| `session_required` | The issue is in several sessions and none is chosen. The developer chooses: `arcus issue show <KEY> --session <id or human id>`. Then push again |
| `session_not_found` | QI has no such session for the issue. `arcus issue show <KEY>` lists the sessions. The developer chooses one. Push again |
| `session_closed` | The chosen ad hoc session is closed. The developer chooses an open session, or the new tests go with `--new --unmapped` |
| `sprint_closed` | QI takes no new versions for this issue. Read the context again. Or use an issue of an open session that links to it |
| `context_stale` | The story changed after you read it. Read the context again, read each case's suggested steps, update, run, push |
| `case_not_found` | Wrong case id or project. For a file whose case was deleted: `arcus test detach <path>`, or `arcus test push <path> --new` |
| `policy_forbids` | The user's Arcus role does not allow it. Ask a project admin. Do not retry |
| `project_not_found`, `project_scope_required` | Wrong project, or an old CLI. Update the CLI |

## Accept results

The developer does not accept: a reviewer accepts in QI. This list only helps you read a result the user asked for. `arcus test accept` gives, per file, `accepted`, `already_accepted` (case versions are off and QI already shows the script as accepted: nothing was sent), `skipped` or `refused`. Reasons from the CLI: `unbound`, `missing`, `no_shadow`, `automation_behind`, `modified`, `case_not_found` (the case was deleted: `arcus test status`), `case_unmapped`, `head_moved`. Reasons from QI: `head_rejected`, `case_changed`, `policy_forbids`, `arcus_unavailable` and `arcus_error`. `ok: false` gives exit `1`.


## `arcus test pull`: result per file

`up_to_date`, `updated`, `merged`, `conflict` (exit `1`; markers are in the file), `kept_ours`, `taken_theirs`, `automation_behind`, `automation_unavailable` (a script edited in Arcus cannot be read yet: do not push that file, pull again later), `rebuilt`, `skipped`. With case versions off: `versions_off` (nothing changed: there is no head to pull). While QI changes the mode: `versions_changing` (nothing changed: try again later).

## `arcus issue verify`: verdict per case

`covered` (passed), `failing`, `missing` (no script in QI, no file), `local_only` (QI holds no script yet: push it), `rejected` (listed, not run). `ran` says if the file or QI's script ran. `local_differs` means the file is not the text QI holds. Exit `1` unless every case is `covered` or `rejected`.

## `arcus test run`

JSON `run.status`: `passed`, `failed`, `refused` (did not compile; no run started), `interrupted` (not a verdict). Exit `0` for passed, `1` for the others, `3` when this machine cannot run it. Only `passed` and `failed` runs are kept as evidence for a push: a failed run is sent as failed. See `${CLAUDE_PLUGIN_ROOT}/references/running.md`.
