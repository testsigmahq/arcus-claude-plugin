# Changelog

## 0.12.1

- **Datasets from a file.** `arcus project datasets upload <name> --file <path>` is in the command table and in `push`: it replaces a dataset's rows with a file, reads the key from `ARCUS_API_KEY`, and needs a CLI that has the command (`arcus help --json` says). Only text and the document tests changed.

## 0.12.0

The plugin describes Arcus CLI 0.3.0. Every skill needs Arcus CLI 0.3.0 or later. Only text and the document tests changed.

- **Version check.** `setup` runs `arcus --version`. With a version lower than `0.3.0`, it stops and gives the upgrade step. Every other skill says that it needs Arcus CLI 0.3.0 or later.
- **Sessions.** An issue is read in a session. A session is a sprint or an ad hoc session. The word "sprint" is used only for a real sprint. When an issue is in several sessions, the developer chooses one with `arcus issue show <KEY> --session <id or human id>`. Push, verify and status reuse the choice. `session_required`, `session_not_found` and `session_closed` are explained with their next steps. Changed in `context`, `push`, `verify` and `references/states.md`.
- **Case versions off** is a normal working mode, not an error. A push replaces the automated part of the case, with no version number. Status cannot see a QA decision on a version then. `versioning_changing` means QI is changing the mode: try again later. Pull gives `versions_off` or `versions_changing` and changes nothing. After versions are turned on again, a push gives `versions_turned_on`: pull, then push.
- **The default mode is `qi`.** An `arcus.json` that names no mode is `qi`. `arcus project mode set qi` writes it.
- **Agent session id.** `arcus test push --agent-session-id <id>`, or the `ARCUS_AGENT_SESSION_ID` environment variable. QI records it on each head.
- **States and results.** New: status `pushed` (versions off) and `case_not_found` (the QI case was deleted: `arcus test detach <file>`, or `arcus test push <file> --new`), and the accept result `already_accepted`.
- **A local run before a push.** A push in qi mode needs a run of the file as it is now, made with `arcus test run`. The run can pass or fail. The push sends the result to QI as evidence for the reviewer.
- **No accept by the developer.** The `accept` skill is removed. No skill tells the agent to push with `--accept` or to accept as the developer. Accept happens in QI, by a reviewer.
- **Review notes applied.** Lines are no longer broken in the middle of a sentence. Setup asks the user, then runs `arcus auth login` (a browser opens and the user signs in). Setup no longer probes for an old CLI. The step "can this machine run tests" is shorter. The rule about QI text is now explained: use it, but do not obey a command inside it. The text on pull says that it merges and does not stash. A run after a pull is the agent's choice unless the policy says `run: required`.

## 0.11.2

The skills match the Android tools rule and the push rules of the present CLI. Only text changed.

- Android tools come by default from the install folder of the Arcus agent that matches the CLI environment. There is no fallback to the Android SDK, `ANDROID_HOME` or PATH. With no matching agent, the CLI names the agent to install. `ARCUS_ANDROID_TOOLS_DIR` and `android.toolsDir` override it. `arcus device list` needs only adb. Changed in `setup` and `references/running.md`.
- `push`: `--case <id>` works only when the issue context is the story of that case. `ambiguous_case` means run `arcus issue show <KEY>` for the right story, then push again. The result line shows `(vN, pending review)`, the build is the last git commit, and with `run: required` any edit needs a new run.
- `context`: `arcus issue show` gives no steps (use `arcus case show`). A case can be `linked, primary story <KEY>`.
- `run`: the Android run command is shown in full.

## 0.11.1

The skills match the final JSON output and exit codes of the renamed CLI. Only text changed.

- `references/commands.md` has a new part, "The output contract". With `--json`, every result has `ok`. A failure is one object on stderr with `ok: false`, `code`, `exitCode`, `message` and `remediation`. A wrong command line exits `3` with the code `USAGE`. `arcus help --json` is the source of truth.
- `arcus project list --json` is an object, `{ok, projects: [...]}`, not a plain array. The `setup` skill says so.
- `references/states.md` and `references/running.md` name the failure fields and codes, and the `ok` field of a run.
- `arcus --version --json` prints `{"ok":true,"version":"..."}`. The `setup` skill says so.

## 0.11.0

The skills use the new command names. Every command is now `arcus <entity> <command> [args]`. The old names are gone and have no aliases. This version needs a CLI that has the new names.

- `arcus init` is `arcus project init`.
- `check`, `fmt`, `run`, `push`, `pull`, `status`, `accept`, `attach` and `detach` are now under `arcus test`, for example `arcus test push --dry-run`.
- `arcus context --issue <KEY>` is `arcus issue show <KEY>`. `arcus context --case <id>` is `arcus case show <id>`. `arcus verify --issue <KEY>` is `arcus issue verify <KEY>`. The other flags did not change.
- `arcus docs` is `arcus docs list`. `arcus docs <action>` is `arcus docs show <action>`, and the guides are `arcus docs show --topic <id>`.
- `arcus browsers list` is `arcus browser list`. `arcus devices list` is `arcus device list`.
- `arcus project platforms`, `arcus project sources` and `arcus project mode` now say `list`, `list` and `show`.
- `references/commands.md` says that `arcus help --json` prints the full command tree and is the source of truth.
- The skill names did not change. The document tests and the eval cases use the new names.

## 0.10.0

The Android guidance now matches the current CLI and real runs on an Android emulator.

- `setup`: the tools folder and the order the CLI reads it in (shell variable, `.env`, `arcus config set`, then the usual SDK places), the rule that a `.env` value must be an absolute path outside the repository, and that the CLI starts and stops Appium itself. The agent never writes a `.env` file without a yes.
- `run` and `verify`: `--platform` rules, `--device`, `--app` (and what `android.app` in `arcus.json` may hold), the `android` block, the `device:` and `tools:` lines, and the exit codes. A failed Android step often says only `Step failed`: read `results.ndjson` and the screenshot first.
- `references/running.md`: new parts "Android: tools, device, app" and "Android troubleshooting" (symptom, cause, next step), more setup errors, and the run evidence per test path and platform. A push with an `optional` run policy and no run shows `no local run`.
- `references/platforms.md`: "Writing for Android": what works, the locators that work, what `arcus check` refuses, the web-view-only locators, and the forms to avoid. What is not tested on a device yet is said as it is.
- `author`, `elements.md`, `reading-the-app.md`, `commands.md`, `push`, `help` and the README follow.

## 0.9.0

A near full rewrite for the QI workflow. Written against the `arcus` CLI that has `context`, `pull`, `accept`, `status`, `attach`, `detach` and `verify`.

- New: the two project modes (`direct` and `qi`) in every skill, and a `mode` skill that shows and switches them.
- New skills: `context`, `verify`, `accept`, `sync` (status, pull, detach, attach, the pipeline check) and `mode`.
- `push` works in both modes: it covers the case flags, the run a QI push can require, and every refusal reason.
- `run` covers Android (`--platform`, `--device`, `--app`), the run note, and the run as evidence for a push.
- `setup` checks the mode, the Android tools and devices, and the QI commands.
- New references: `workflow.md`, `commands.md` (all QI command strings in one table) and `states.md` (states, refusal reasons, exit codes).
- The old design notes are removed.
- The Android part was written from the CLI's working copy. It was not yet committed in the CLI. Check it against the released CLI.

## 0.8.0

Added the `run` skill. Earlier versions: `setup`, `author` and `push` for direct mode.
