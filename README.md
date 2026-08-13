# Keystroke Awareness Lab

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Purpose](https://img.shields.io/badge/purpose-security%20awareness-blue)
![Data](https://img.shields.io/badge/data-local%20only-success)

A consent-based Python demonstration showing how easily desktop keystrokes can
be observed—and why endpoint hygiene, least privilege, and careful software
review matter.

> [!WARNING]
> Use this project only in a controlled lab on a device you own or have explicit
> permission to test. Use fake text only. Never record passwords, financial
> information, private conversations, or another person's activity.

## Why I built this

I created this project to study keyboard event listeners from both an
engineering and defensive-security perspective. The demonstration deliberately
remains visible, consent-gated, time-limited, and local. It does not implement
stealth, persistence, remote transmission, or credential theft.

The project highlights an important defensive lesson: apparently simple input
utilities can access highly sensitive data, so software provenance, endpoint
monitoring, and user awareness are essential.

## Features

- Exact consent phrase required before the listener starts
- Recording begins paused and is visibly controlled with `F12`
- Immediate shutdown with `Esc`
- Automatic session timeout, capped at five minutes
- Timestamped, line-buffered local event log
- Owner-only log permissions on operating systems that support POSIX modes
- No network communication, persistence, concealment, or autostart behavior
- Unit tests for key-event formatting

## Safety design

| Risk | Project control |
| --- | --- |
| Accidental recording | Explicit consent plus recording starts paused |
| Forgotten running process | Configurable timeout with a five-minute maximum |
| Accidental publication | `logs/` and generated session files are Git-ignored |
| Remote data exposure | No network or upload functionality exists |
| Hidden monitoring | Visible terminal status and documented controls |
| Excessive file access | A single local log is opened once and closed cleanly |

These controls reduce risk but do not make it safe to type real sensitive data.
The listener is desktop-wide while active, so a disposable virtual machine is
the recommended environment.

## How it works

```mermaid
flowchart TD
    A[Launch program] --> B{Consent phrase correct?}
    B -- No --> C[Exit without recording]
    B -- Yes --> D[Start visible paused session]
    D --> E{Operator action}
    E -- F12 --> F[Record or pause]
    E -- Esc or timeout --> G[Close local log and exit]
    F --> E
```

The program uses `pynput` to receive keyboard events. When recording is enabled,
each event is converted to a readable value, timestamped, and written to a
local file. Control keys such as `F12` and `Esc` are handled by the application
and are not recorded as user input.

## Screenshots

**1. Consent warning**
![Consent warning](docs/screenshots/01-consent-warning.png)
The program requires an exact consent phrase before anything starts. No
recording happens until this is typed.

**2. Authorized session start**
![Authorized session](docs/screenshots/02-authorized-session.png)
Once consent is given, the session opens in a visibly paused state — nothing
is captured until the operator explicitly enables recording.

**3. Controlled recording session**
![Controlled session](docs/screenshots/03-controlled-session.png)
Recording status is always visible in the terminal, with `F12` toggling
between paused and active states.

**4. Sanitized event log**
![Sanitized log](docs/screenshots/04-sanitized-event-log.png)
A local, timestamped log containing only fake demonstration keystrokes —
never real credentials or private data.

**5. Passing test suite**
![Tests passing](docs/screenshots/05-tests-passing.png)
Unit tests verifying key-event formatting behave as expected.

## Controlled-lab setup

### Requirements

- Python 3.10 or newer
- Windows, macOS, or a Linux desktop session supported by `pynput`
- A disposable VM is strongly recommended

### Installation

```bash
git clone https://github.com/sepehr-sanaei/keystroke-awareness-lab.git
cd keystroke-awareness-lab
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

## Usage

Close all applications containing private information. Then run:

```bash
python keystroke_awareness.py
```

Read the warning and type `I CONSENT`. The session initially remains paused:

- Press `F12` to start or pause recording.
- Type only fake test text.
- Press `Esc` to close the log and exit.
- The default session ends automatically after 120 seconds.

To choose a shorter duration and a different local output folder:

```bash
python keystroke_awareness.py --duration 60 --output-dir demo-logs
```

The duration must be between 1 and 300 seconds.

## Running tests

```bash
python -m unittest discover -s tests -v
```

## Suggested demonstration

1. Start a clean disposable VM.
2. Open a text editor containing only synthetic text.
3. Show the consent warning and paused initial state.
4. Enable recording with `F12`, type a short fake sentence, and pause it.
5. Exit with `Esc` and display the resulting sanitized log.
6. Delete the demonstration log after taking redacted screenshots.

## Defensive perspective

Security teams can reduce exposure through application allow-listing, endpoint
detection and response tools, least-privilege accounts, software inventory,
code-signing policies, and employee awareness. Defenders should investigate
unexpected processes that subscribe to global input events—especially when
combined with persistence, concealment, or outbound network traffic.

This demonstration intentionally contains none of those additional behaviors.

## Limitations

- Keyboard-access permissions vary by operating system.
- Some Linux Wayland sessions restrict or prevent global input listeners.
- The program cannot reliably determine whether another application's field is
  a password field; the operator must close sensitive applications.
- Text logs remain sensitive until deleted, even when they contain only test
  data.
- This is an educational lab, not production monitoring software.

## Repository structure

```text
keystroke-awareness-lab/
├── keystroke_awareness.py
├── tests/
│   └── test_format_key.py
├── docs/
│   └── screenshots/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
└── SECURITY.md
```

## Responsible-use statement

Unauthorized monitoring may violate privacy, computer-misuse, employment, and
wiretapping laws. The user is responsible for obtaining informed authorization
and following all applicable rules. See [SECURITY.md](SECURITY.md) before use.

## License

Released under the [MIT License](LICENSE). The license does not override the
responsible-use and authorization requirements described above.