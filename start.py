"""The menu. Double-click Start.command, or run: .venv/bin/python start.py"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).parent
STEPS = {"1": ["open", "outputs/dsp_credit_benchmark.xlsx"], "2": ["open", "outputs/DSP_DISCOVERY_STRATEGY_DECK.md"], "4": [sys.executable, "audit.py"],
         "5": ["open", "outputs/CREDIT_VISIBILITY_BRIEF.html"], "6": ["open", "outputs/INTERVIEW_OUTLINE.md"],
         "7": ["open", "outputs/CREDIT_VISIBILITY_SLIDES.pptx"], "0": ["open", "outputs/PROJECT_PANEL.html"]}
MENU = """
CREDIT VISIBILITY BENCHMARK

  0  Open the review panel (start here: slides, tracks and every file)
  1  Open the workbook
  2  Open the strategy deck
  3  Rebuild everything from the saved data
  4  Check the finished files
  5  Open the short brief
  6  Open the interview outline
  7  Open the PowerPoint
  q  Quit
"""


def rebuild():
    for step in ("collect.py", "score.py", "workbook.py", "deck.py", "brief.py", "slides.py", "panel.py", "audit.py"):
        print(f"\n--- {step}")
        if subprocess.run([sys.executable, step], cwd=ROOT).returncode:
            print(f"Stopped at {step}.")
            return


if __name__ == "__main__":
    if "rebuild" in sys.argv:
        rebuild()
        sys.exit()
    while (choice := input(MENU + "\nChoose: ").strip().lower()) != "q":
        rebuild() if choice == "3" else subprocess.run(STEPS[choice], cwd=ROOT) if choice in STEPS else print("Type a number from 0 to 7, or q.")
