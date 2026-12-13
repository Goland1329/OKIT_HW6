from pathlib import Path
import subprocess
import sys


def main() -> int:
    checks = [
        ("Black", ["black", "--check", "--diff", "src", "tests"]),
        ("Flake8", ["flake8", "src", "--extend-ignore=CCR001"]),
        (
            "Когнитивная сложность",
            ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
        ),
        ("Pyrefly", ["pyrefly", "check"]),
        ("Vulture", ["vulture", "src", "vulture_whitelist.py"]),
        ("Bandit", ["bandit", "-r", "src"]),
        ("Pytest", ["pytest"]),
    ]

    report = ["# Результаты проверок", ""]
    failed = False
    for title, command in checks:
        print(f"\n=== {title} ===", flush=True)
        result = subprocess.run(
            [sys.executable, "-m", *command],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        print(result.stdout, end="")
        print(f"Код завершения: {result.returncode}", flush=True)
        if result.returncode:
            failed = True

        report.extend(
            [
                f"## {title}",
                "",
                f"`python -m {' '.join(command)}`",
                "",
                f"Код завершения — `{result.returncode}`.",
                "",
                "```text",
                result.stdout.strip() or "(пустой вывод)",
                "```",
                "",
            ]
        )

    Path("static-analysis.md").write_text("\n".join(report), encoding="utf-8")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
