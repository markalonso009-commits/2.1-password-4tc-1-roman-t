# 🔐 CipherMail • Desktop Application
### Cryptographic Password & Gmail Alias Generator

Modern, native Python desktop application built with `CustomTkinter` and Python's OS-level cryptographic random engine (`secrets` module).

---

## 🚀 How to Run

### Method 1: Double-Click Launcher
Double-click `run_desktop_app.bat` in this folder.

### Method 2: Command Line
```bash
"C:\ProgramData\miniconda3\python.exe" desktop_app.py
```
*(or `python desktop_app.py` if Python is added to your PATH)*

---

## 📦 Requirements & Installation
- Python 3.10+
- `customtkinter>=6.0.0`

If needed, install dependencies via:
```bash
"C:\ProgramData\miniconda3\python.exe" -m pip install -r requirements.txt
```

---

## ✨ Features

### 1. 🔑 Cryptographic Password Generator
- **True OS Entropy**: Powered by Python's `secrets` module (`secrets.choice`, `secrets.randbelow`) ensuring cryptographically secure pseudo-random numbers with zero modulo bias.
- **Length Slider**: 8 to 64 characters with quick preset chips (`12`, `16`, `20`, `24`, `32`).
- **Character Types**: Uppercase (A-Z), Lowercase (a-z), Numbers (0-9), and Symbols (`!@#$%^&*...`).
- **Avoid Ambiguous Characters**: Filter out confusing characters like `l`, `1`, `I`, `0`, `O`, `|`.
- **Live Strength & Entropy Meter**: Real-time evaluation of entropy bits, tier categorization (Weak, Medium, Strong, Very Strong), and brute-force resistance time estimation.
- **Session History**: Stores recent passwords with timestamps and one-click copy buttons.

### 2. ✉️ Gmail Address & Variant Matrix
- **Dot (.) Invariance**: Generates dots variations in username (`a.lexmorgan`, `al.ex.morgan`, etc.) which Google routes to the same inbox.
  - Pattern styles: *Randomized*, *Single Moving Dot*, *Alternating Dots*.
  - Quantity control: `10`, `25`, `50`, `100`, or *All*.
- **Plus (+) Aliases**:
  - Custom tag builder (`username+netflix@gmail.com`).
  - Quick category chips (netflix, amazon, spotify, shopping, finance, trial, auto-date).
  - Batch generator for 15 top services in 1-click.
- **Hybrid Mode**: Combines dot variations with a service tag (`u.ser.name+signup@gmail.com`).
- **Live Search & Filter**: Instant filtering of generated addresses.
- **Copy All & Export**: One-click copy of all filtered addresses or export to `.txt`.

### 3. ⚡ Quick Account Registration Kit
- Generate a paired email alias and 20-character high-entropy password for any website in one click.
- "Copy Both" button formats email and password ready for sign-up forms.

### 4. 🎨 Design & Experience
- Dark and Light mode toggle with smooth appearance mode switching.
- High-contrast visual feedback on copy actions (`✓ Copied!`).
- Auto-centered window on desktop launch.
