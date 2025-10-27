## GPA Calculator (NUST) - Python PyQt5

Grade points: A=4.0, B+=3.5, B=3.0, C+=2.5, C=2.0, F=0.0, XF=0.0. Ignored: I, W, Q, T.

- Unlimited semesters and courses per semester (dynamic add/remove)
- Grade dropdown and credit hours input per course
- SGPA per semester
- Prior CGPA and prior credits inputs to compute overall CGPA
- Reset All

### Project structure (current)

- `GPAcalc.py` — main PyQt5 application entry point
- `GPAcalc_exe/qt_app.exe` — packaged Windows executable (with bundled Qt runtime)

### How to run

- Option 1 (recommended for Windows users):
  - Double‑click `GPAcalc_exe/qt_app.exe`

- Option 2 (run from source):
  - Requires Python 3.9+
  - Install dependency:

```
pip install PyQt5
```

  - Launch:

```
python GPAcalc.py
```

### Notes

- Ignored grades (I, W, Q, T) do not affect numerator or denominator.
- Invalid/blank credits are treated as 0.
- CGPA = (currentQuality + priorCGPA × priorCredits) / (currentCredits + priorCredits).

