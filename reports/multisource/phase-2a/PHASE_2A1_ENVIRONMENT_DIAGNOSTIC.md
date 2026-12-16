# PHASE 2A.1 ENVIRONMENT DIAGNOSTIC

**Timestamp (Local):** `2026-12-12T14:52+07:00`
**Repository:** `D:\CSA\MusicScope AI`
**Expected branch / HEAD:** `phase-8-accuracy-reliability` / `73f7ac27ff444595f909bdb3351f3645da25230a`
**Scope:** Python launch diagnostics only. No source, test, dependency, dataset, model, or output files were intentionally edited.

## Summary

The project virtual environment is present and its `pyvenv.cfg` is internally consistent with Python `3.14.8`, but its configured base interpreter is under `C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\`. Attempts from the agent shell to execute that runtime and the `python`/`py` Windows app-execution aliases failed with OS-level access errors.

This is **not evidence that Python is absent or machine-wide broken**: an existing interpreter at `C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\python.exe` ran successfully as Python `3.12.16`. It also completed `pip check` and compilation of the repository Python files.

The evidence points to a **path-specific execution restriction in the current Copilot agent shell/sandbox**, not a general VS Code terminal or Python installation failure. The available evidence does not establish whether the same 3.14 executable works in an ordinary, non-agent PowerShell session.

The `.venv` is **structurally plausible but not runtime-validated**: its launcher is present, and its configuration points to an installed 3.14.8 runtime, but that runtime could not be launched from this agent session. Do not treat tool exit code `103` by itself as proof that Python is corrupt.

## 1. Environment Inspection

### PowerShell and working directory

Command:

```powershell
$PSVersionTable
Get-Location
```

Output:

```text
PSVersion                    5.1.26100.10248
PSEdition                    Desktop
PSCompatibleVersions         {1.0, 2.0, 3.0, 4.0...}
BuildVersion                 10.0.26100.10248
CLRVersion                   4.0.30319.42000
WSManStackVersion            3.0
PSRemotingProtocolVersion    2.3
SerializationVersion         1.1.0.1
Path                         D:\CSA\MusicScope AI
```

### Command resolution and PATH

Commands:

```powershell
Get-Command python -All
Get-Command py -All
Get-Command pytest -All
where.exe python
where.exe py
where.exe pytest
```

Resolved commands:

```text
python.exe  Application  C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\python.exe
python.exe  Application  C:\Users\Admin\AppData\Local\Python\bin\python.exe
py.exe      Application  C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\py.exe
pytest.exe  Application  C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\Scripts\pytest.exe
```

`where.exe` output:

```text
C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\python.exe
C:\Users\Admin\AppData\Local\Python\bin\python.exe
C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\py.exe
C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\Scripts\pytest.exe
```

The first `python` PATH entry is a WindowsApps reparse-point app alias, not a standalone interpreter. `py` also resolves to a WindowsApps alias. The Python Manager launcher under `C:\Users\Admin\AppData\Local\Python\bin\python.exe` is a distinct command but was not executed in this diagnostic.

### Python launcher registration

Command:

```powershell
py -0p
```

Output:

```text
Program 'py.exe' failed to run: The file cannot be accessed by the system
FullyQualifiedErrorId: NativeCommandFailed
```

The command resolves to `C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\py.exe`. After this path failed, `py --version` and `py -3.14 --version` were not retried through that same launcher path.

### Project virtual environment

Commands:

```powershell
Test-Path 'D:\CSA\MusicScope AI\.venv\Scripts\python.exe'
Get-Item 'D:\CSA\MusicScope AI\.venv\Scripts\python.exe'
Get-Content 'D:\CSA\MusicScope AI\.venv\pyvenv.cfg'
```

Output:

```text
Test-Path: True
FullName: D:\CSA\MusicScope AI\.venv\Scripts\python.exe
Length: 255200
Attributes: Archive
FileDescription: Python
OriginalFilename: py.exe
FileVersion: 3.14.8
```

`pyvenv.cfg`:

```text
home = C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64
include-system-site-packages = false
version = 3.14.8
executable = C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe
command = C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe -m venv D:\CSA\MusicScope AI\.venv
```

The venv launcher is present; its configuration points to the 3.14.8 runtime at the path that was denied by the agent shell. Metadata alone cannot prove that the venv runs correctly.

### App aliases, ACL metadata, and session indicators

`C:\Users\Admin\AppData\Local\Microsoft\WindowsApps\python.exe`, `python3.exe`, and `pythonw.exe` are zero-byte `Archive, ReparsePoint` entries. The equivalent `py.exe` command was found at this WindowsApps directory. No matching Python `App Paths` registry entries were returned by the queried registry locations.

Read-only ACL inspection showed:

- The 3.14 base `python.exe` grants the current user SID `ReadAndExecute, Synchronize`; Administrators and SYSTEM have `FullControl`.
- `.venv\Scripts\python.exe` grants `BUILTIN\Users` `ReadAndExecute, Synchronize`.
- The existing Applio Python grants the current user `FullControl`.

The agent environment exposes `COPILOT_AGENT_SESSION_ID`, `COPILOT_CLI`, and `COPILOT_HOME`. The supplied session environment states that shell commands run in an OS-level restricted sandbox. `whoami.exe` returned `desktop-78v45m6\admin`; the shell process is Windows PowerShell.

These observations support a sandbox execution restriction rather than an NTFS ACL denial for the user account. No ACL, alias, registry, or sandbox setting was changed.

## 2. Executable Access Tests

Commands and results:

| Command | Result |
|---|---|
| `python --version` | Failed: `Program 'python.exe' failed to run: The file cannot be accessed by the system`; command resolves first to the WindowsApps alias. |
| `py -0p` | Failed: `Program 'py.exe' failed to run: The file cannot be accessed by the system`; command resolves to the WindowsApps alias. |
| `py --version` | Not retried after `py -0p` failed on the same executable path. |
| `py -3.14 --version` | Not retried after `py -0p` failed on the same executable path. |
| `& 'D:\CSA\MusicScope AI\.venv\Scripts\python.exe' --version` | Earlier agent-shell attempt failed: `did not find executable at 'C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe': Access is denied` (tool exit code `103`). |
| `& 'C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe' --version` | Not retried: the same underlying executable path was already denied by the venv launch attempt. |

The launcher error names the `.venv` base interpreter. It does not show a missing file: `Test-Path` is true, file metadata identifies Python 3.14.8, and ACL inspection grants the current user read/execute access. The sandbox may impose execution restrictions independent of NTFS ACLs.

## 3. Existing Working Interpreter

The following already-installed interpreter executed normally:

```text
C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\python.exe
Python 3.12.16
```

No Python was installed and no environment was recreated.

## 4. Optional Validation Using the Working Interpreter

Commands and exact results:

```powershell
& 'C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\python.exe' -m pip --version
```

```text
pip 26.3 from C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\Lib\site-packages\pip (python 3.12)
```

```powershell
& 'C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\python.exe' -m pip check
```

```text
No broken requirements found.
```

```powershell
& 'C:\Users\Admin\AppData\Local\Applio\data\python\cpython-3.12.16-windows-x86_64-none\python.exe' -m compileall -q 'D:\CSA\MusicScope AI\src' 'D:\CSA\MusicScope AI\scripts' 'D:\CSA\MusicScope AI\tests'
```

```text
compileall exit code: 0
```

These checks use the Applio Python 3.12 environment, not the project `.venv`; they do not prove dependency compatibility or test behavior in the project's configured Python 3.14 environment. No test suite was run.

## 5. Root Cause and Scope

**Most likely root cause:** the current Copilot agent execution sandbox denies launching executables from the `C:\Users\Admin\AppData\Local\Python\...` runtime path and denies the WindowsApps Python aliases. The venv launcher cannot start because its configured base runtime is in that blocked path.

**Scope assessment:** this is not machine-wide Python failure. Python 3.12.16 from a different installed path runs in the same PowerShell agent session. The failure appears path-specific to the agent sandbox. It is not established whether the 3.14 base executable will run in an ordinary PowerShell session outside that sandbox.

**Not established:** whether the 3.14 runtime itself is corrupted, whether the 3.14 app/launcher registration is healthy, or whether the `.venv` can run outside the agent sandbox. There is no evidence supporting a claim that the venv is corrupt.

## 6. Minimal Recovery Recommendation

1. In the user's normal PowerShell terminal outside the Copilot agent sandbox, test the configured base runtime:

   ```powershell
   & 'C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe' --version
   ```

2. If it reports Python `3.14.8`, test the existing project environment:

   ```powershell
   & 'D:\CSA\MusicScope AI\.venv\Scripts\python.exe' --version
   & 'D:\CSA\MusicScope AI\.venv\Scripts\python.exe' -m pip check
   ```

3. If the user needs Python execution inside this agent session, update the applicable sandbox policy to permit execution of the specific base runtime path `C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe` and its venv launcher, then retry from a new authorized session. Do not change filesystem ACLs, reinstall Python, recreate `.venv`, or alter dependencies based on the current evidence.

Python 3.12.16 is available for other diagnostics, but do not use its Applio environment as a silent substitute for project tests until its dependency set is confirmed appropriate.

## 7. Git Integrity

Final observed repository state:

```text
Branch: phase-8-accuracy-reliability
HEAD:   73f7ac27ff444595f909bdb3351f3645da25230a
```

`git diff --check` reported no whitespace errors (only Git's existing LF-to-CRLF advisory messages). The existing dirty worktree state from Phase 2A remediation and provenance/report artifacts remained. No source, test, dependency, export, PR #5 worktree, or branch was intentionally modified as part of this environment diagnostic. No commit, push, branch switch, install, or environment recreation occurred.
