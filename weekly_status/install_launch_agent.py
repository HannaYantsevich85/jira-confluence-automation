import argparse
import plistlib
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LABEL = "com.local.weekly-status-report"
AGENT_PATH = (
    Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
)
LOG_DIR = ROOT / "logs"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Write the Friday 15:00 weekly report LaunchAgent plist."
    )
    parser.add_argument(
        "--install",
        action="store_true",
        required=True,
        help="Create the LaunchAgent plist without loading it.",
    )
    parser.parse_args()

    AGENT_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if AGENT_PATH.exists():
        raise FileExistsError(
            f"{AGENT_PATH} already exists; inspect it before replacing it."
        )

    configuration = {
        "Label": LABEL,
        "ProgramArguments": [
            sys.executable,
            str(ROOT / "weekly_status_report.py"),
        ],
        "WorkingDirectory": str(ROOT),
        "RunAtLoad": False,
        "StartCalendarInterval": {
            "Weekday": 5,
            "Hour": 15,
            "Minute": 0,
        },
        "StandardOutPath": str(LOG_DIR / "launchd.out.log"),
        "StandardErrorPath": str(LOG_DIR / "launchd.error.log"),
    }
    AGENT_PATH.write_bytes(plistlib.dumps(configuration))
    AGENT_PATH.chmod(0o600)
    print(f"Wrote {AGENT_PATH}")
    print(
        "Load it with: "
        f"launchctl bootstrap gui/$(id -u) {AGENT_PATH}"
    )
    print(
        "The schedule uses the Mac's local timezone; set macOS to "
        "Europe/Warsaw for Friday 15:00 Europe/Warsaw."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
