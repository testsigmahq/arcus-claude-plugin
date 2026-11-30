---
name: setup
description: Use when a developer wants to start using Arcus in a repo, or when authoring, running or pushing fails because something may be missing. Checks the arcus CLI, the sign-in, the project, its mode (direct or qi), its platforms, and whether this machine can run web and Android tests. Reports what is ready and stops with the one next step. Changes only local files, and only after the user agrees. Not for switching the mode of a working project (use mode).
---

# Setup: is this repo ready for Arcus?

This plugin describes Arcus CLI 0.3.0. Every skill needs Arcus CLI 0.3.0 or later, and this skill checks it first.

Read `${CLAUDE_PLUGIN_ROOT}/references/workflow.md` first if you do not know the two modes. Check in this order, cheapest first. Stop at the first thing that is not true.

You never handle a password, a token or an API key. Setup reads from Arcus and QI. It writes only to the repo and to the CLI settings, and only after the user says yes.

## 1. The CLI and its version

Run `arcus --version`. (`arcus --version --json` prints `{"ok":true,"version":"..."}`.)

- Not found: stop. Say the CLI is not installed. Give one command: `npm i -g @testsigma/arcus-cli` (Node 22 or newer). Do not install it for the user.
- Found, and the version is lower than `0.3.0`: stop. Say that this plugin needs Arcus CLI 0.3.0 or later, and give the upgrade step: `npm i -g @testsigma/arcus-cli@latest`. Do not upgrade it for the user. Run `arcus --version` again after the user upgrades.
- Found, and the version is `0.3.0` or later: go on.

## 2. The sign-in

Run `arcus auth status --json`. If `loggedIn` is `false`, tell the user that a sign-in is needed. Ask which region the account is in (`us`, `in` or `eu`). Never guess it from the locale or the email. After the user says yes, run:

```
arcus auth login --region us     # us, in or eu
```

This opens a browser. The user signs in there, and the browser returns to the CLI. You do not see or type any credential. Wait for the command to end, then check `arcus auth status` again. Exit `2` from any later command also sends the user back here. Note: `arcus test run`, `arcus test check`, `arcus test fmt` and `arcus docs` need no sign-in.

## 3. The project and its mode

Find `arcus.json` here or above.

### No `arcus.json`

1. Run `arcus project list`. Show the projects. The user picks one. Do not pick for them. With `--json` the answer is an object, `{ok, projects: [...]}`, not a plain array.
2. Ask where tests go, only for the first project: the default `tests/arcus`, or `.` for a repo that holds only Arcus tests.
3. Ask the platforms: `web`, `android`, `ios`, or a mix. Default `web`. More platforms make `arcus test check` stricter.
4. Ask the mode, in plain words. **direct**: a push puts tests in Arcus at once. **qi**: a push sends tests to QI as versions that a reviewer accepts. Without `--mode`, the CLI picks `qi` when the account uses QI case versions, and stops when it cannot tell. Do not choose for the user.
5. Say what `arcus project init` does (it writes `arcus.json`, makes `<folder>/<project>/tests/` and `elements/`, adds `.arcus/` to `.gitignore`). After a yes, run:

   ```
   arcus project init --project <id> [--dir <folder>] --mode <direct|qi> [--platforms <list>]
   ```

### There is an `arcus.json`

- Run `arcus project mode show`. It prints the mode, and says when `arcus.json` names none (then it is `qi`). To write the mode in the file, `arcus project mode set qi` (ask the user first, see `/arcus:mode`). A line that says the lock and the mode disagree means: stop and use `/arcus:mode`.
- Region: each project has a `region`. It must equal the signed-in region, or a push stops with exit `2`.
- Several projects: ask which one, and pass `--project <name>` to later commands.
- Platforms: `arcus project platforms list`. To change, after a yes: `arcus project platforms add <platform>` or `remove`.

## 4. Look at the repo

- `arcus.lock` must be committed. If `git check-ignore arcus.lock` prints it, tell the user to remove it from `.gitignore`.
- Fresh clone in qi mode (a lock, no `.arcus/`): tell the user to run `arcus test pull --rebuild` once (`/arcus:sync`).
- Fresh clone in direct mode: the first push adopts files equal to Arcus and refuses files that differ.

## 5. Can this machine run tests?

This step never stops setup. It matters only for `/arcus:run` and `/arcus:verify`. Check only the platforms the project lists.

- Web: `arcus browser list`. It lists the browsers that are ready. A message that starts `Cannot reach` means the local agent is not running. The user must start it. You cannot.
- Android: `arcus device list`. Ready means state `device`. `unauthorized` and `offline` need the user (unlock the phone and accept the USB prompt, or reconnect it, or restart the emulator). With no device, the user connects one or starts an emulator. Several ready devices are fine: a run then needs `--device <serial>`.
- The Android tools (adb and Appium) come from the install folder of the Arcus agent that matches the CLI environment. The CLI says which agent to install when it cannot find it. The rules, the override settings and the app settings are in `${CLAUDE_PLUGIN_ROOT}/references/running.md`. Never tell the user to install the Android SDK. Do not start Appium: the CLI does it.
- `ios` runs are not supported.

## 6. Report

```
Ready.
  arcus CLI    installed (<version>)
  signed in    <email>, region <region>
  project      <name>, mode <direct|qi>, platforms <list>, tests in <folder>
  can run      web: <browsers> | android: <device or "no device">
Next: /arcus:context <KEY> (qi), /arcus:author, /arcus:run or /arcus:push
```

When a line is not true, name it, give the one thing to do, and stop.

## What setup does not do

- Write tests, run them, push them, or switch a working project's mode.
- Run `arcus auth login` without the user's yes, or run `arcus test push` or anything else that changes Arcus or QI.
- Edit `arcus.json` beyond the `android` block, or touch `arcus.lock` or `.arcus/`.
