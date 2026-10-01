"""
==============================================================================
CIPHERMAIL DESKTOP • Cryptographic Password & Gmail Alias Generator
==============================================================================
Pure Python desktop application built with CustomTkinter & secrets module.
Features:
- Cryptographically secure password generation with OS-level entropy (secrets module)
- Live password strength meter, entropy bits, and brute-force resistance time
- Gmail Alias (+) and Dot (.) Matrix variant generator
- Instant Registration Kit (paired alias + military-grade password)
- Dark / Light mode toggle
- One-click clipboard copy and text file export
==============================================================================
"""

import sys
import os
import math
import secrets
import string
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

# Set base appearance theme
ctk.set_appearance_mode("dark")  # "dark" or "light"
ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"

# Character sets
UPPERCASE = string.ascii_uppercase
LOWERCASE = string.ascii_lowercase
NUMBERS = string.digits
SYMBOLS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
AMBIGUOUS_CHARS = set("l1I|o0O")

PRESET_SERVICES = [
    "netflix", "amazon", "spotify", "newsletter", "finance",
    "shopping", "trial", "social", "security", "github",
    "apple", "google", "reddit", "receipts", "backup"
]


class CipherMailApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("CipherMail • Secure Password & Gmail Alias Generator")
        
        # Center window on screen
        width = 1000
        height = 760
        self.minsize(860, 640)
        try:
            screen_w = self.winfo_screenwidth()
            screen_h = self.winfo_screenheight()
            x = max(0, (screen_w - width) // 2)
            y = max(0, (screen_h - height) // 2)
            self.geometry(f"{width}x{height}+{x}+{y}")
        except Exception:
            self.geometry(f"{width}x{height}")

        # Application state
        self.password_history = []
        self.is_password_visible = True
        self.current_password = ""
        self.generated_emails = []
        self.kit_password = ""
        self.is_kit_pass_visible = False

        self._build_header()
        self._build_main_tabs()

        # Initial generations
        self.generate_password()
        self.generate_batch_aliases()
        self.generate_kit()

    # -------------------------------------------------------------------------
    # UI: Header
    # -------------------------------------------------------------------------
    def _build_header(self):
        header_frame = ctk.CTkFrame(self, corner_radius=12, fg_color=("gray90", "gray14"))
        header_frame.pack(fill="x", padx=18, pady=(16, 8))

        # Brand / Title
        brand_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        brand_frame.pack(side="left", padx=16, pady=12)

        title_label = ctk.CTkLabel(
            brand_frame,
            text="🔐 CipherMail",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold")
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            brand_frame,
            text="Cryptographic Password & Gmail Alias Generator • Desktop Edition",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=("gray50", "gray60")
        )
        subtitle_label.pack(anchor="w")

        # Right actions (Client-Side Badge & Theme Switcher)
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.pack(side="right", padx=16, pady=12)

        badge_label = ctk.CTkLabel(
            actions_frame,
            text="● 100% Client-Side & Private",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#10b981",
            fg_color=("gray85", "gray20"),
            corner_radius=10,
            padx=10,
            pady=4
        )
        badge_label.pack(side="left", padx=(0, 14))

        theme_switch = ctk.CTkSwitch(
            actions_frame,
            text="Dark Mode",
            command=self._toggle_theme,
            font=ctk.CTkFont(family="Segoe UI", size=12)
        )
        theme_switch.select()  # Start checked for dark mode
        theme_switch.pack(side="left")
        self.theme_switch = theme_switch

    def _toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("dark")
            self.theme_switch.configure(text="Dark Mode")
        else:
            ctk.set_appearance_mode("light")
            self.theme_switch.configure(text="Light Mode")

    # -------------------------------------------------------------------------
    # UI: Main Tabview
    # -------------------------------------------------------------------------
    def _build_main_tabs(self):
        self.tabview = ctk.CTkTabview(self, corner_radius=12)
        self.tabview.pack(fill="both", expand=True, padx=18, pady=(4, 16))

        self.tab_password = self.tabview.add("  🔑 Password Generator  ")
        self.tab_gmail = self.tabview.add("  ✉️ Gmail Alias & Variants  ")
        self.tab_kit = self.tabview.add("  ⚡ Quick Account Kit  ")

        self._build_password_tab(self.tab_password)
        self._build_gmail_tab(self.tab_gmail)
        self._build_kit_tab(self.tab_kit)

    # -------------------------------------------------------------------------
    # TAB 1: PASSWORD GENERATOR
    # -------------------------------------------------------------------------
    def _build_password_tab(self, parent):
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=8, pady=8)

        # 1. Password Display Card
        display_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        display_card.pack(fill="x", pady=(0, 14), padx=4)

        # Top row: title & entropy pill
        top_row = ctk.CTkFrame(display_card, fg_color="transparent")
        top_row.pack(fill="x", padx=16, pady=(12, 4))

        ctk.CTkLabel(
            top_row,
            text="GENERATED PASSWORD",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=("gray40", "gray60")
        ).pack(side="left")

        self.entropy_label = ctk.CTkLabel(
            top_row,
            text="98 bits • Very Strong",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color="#10b981",
            fg_color=("gray75", "gray25"),
            corner_radius=8,
            padx=10,
            pady=2
        )
        self.entropy_label.pack(side="right")

        # Output entry & action buttons
        output_row = ctk.CTkFrame(display_card, fg_color="transparent")
        output_row.pack(fill="x", padx=16, pady=8)

        self.password_entry = ctk.CTkEntry(
            output_row,
            font=ctk.CTkFont(family="Consolas", size=18, weight="bold"),
            height=46,
            corner_radius=8
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_toggle_eye = ctk.CTkButton(
            output_row,
            text="👁",
            width=46,
            height=46,
            font=ctk.CTkFont(size=16),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray35"),
            command=self._toggle_password_visibility
        )
        self.btn_toggle_eye.pack(side="left", padx=(0, 6))

        self.btn_regen = ctk.CTkButton(
            output_row,
            text="🔄",
            width=46,
            height=46,
            font=ctk.CTkFont(size=16),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray35"),
            command=self.generate_password
        )
        self.btn_regen.pack(side="left", padx=(0, 8))

        self.btn_copy_pwd = ctk.CTkButton(
            output_row,
            text="📋 Copy",
            width=100,
            height=46,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5",
            command=self._copy_password
        )
        self.btn_copy_pwd.pack(side="left")

        # Strength Meter Bar
        self.strength_bar = ctk.CTkProgressBar(display_card, height=8, corner_radius=4)
        self.strength_bar.pack(fill="x", padx=16, pady=(6, 4))
        self.strength_bar.set(1.0)
        self.strength_bar.configure(progress_color="#10b981")

        # Crack resistance text
        self.crack_time_label = ctk.CTkLabel(
            display_card,
            text="Brute force resistance: Centuries to crack",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=("gray40", "gray60")
        )
        self.crack_time_label.pack(anchor="w", padx=16, pady=(0, 12))

        # 2. Controls Grid (Length & Character Types)
        controls_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        controls_frame.pack(fill="x", pady=(0, 14), padx=4)
        controls_frame.columnconfigure(0, weight=1)
        controls_frame.columnconfigure(1, weight=1)

        # Left Card: Length Slider & Presets
        length_card = ctk.CTkFrame(controls_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        length_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=0)

        length_header = ctk.CTkFrame(length_card, fg_color="transparent")
        length_header.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(
            length_header,
            text="Password Length",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        ).pack(side="left")

        self.length_val_label = ctk.CTkLabel(
            length_header,
            text="16 chars",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color="#6366f1"
        )
        self.length_val_label.pack(side="right")

        self.slider = ctk.CTkSlider(
            length_card,
            from_=8,
            to=64,
            number_of_steps=56,
            command=self._on_slider_change
        )
        self.slider.set(16)
        self.slider.pack(fill="x", padx=16, pady=8)

        # Preset buttons
        preset_row = ctk.CTkFrame(length_card, fg_color="transparent")
        preset_row.pack(fill="x", padx=16, pady=(4, 14))
        for p_len in [12, 16, 20, 24, 32]:
            b = ctk.CTkButton(
                preset_row,
                text=str(p_len),
                width=42,
                height=28,
                font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
                fg_color=("gray75", "gray25"),
                hover_color=("gray65", "gray35"),
                command=lambda l=p_len: self._set_length(l)
            )
            b.pack(side="left", expand=True, padx=2)

        # Right Card: Character Types & Ambiguous Filter
        charset_card = ctk.CTkFrame(controls_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        charset_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=0)

        ctk.CTkLabel(
            charset_card,
            text="Character Types",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        ).pack(anchor="w", padx=16, pady=(14, 8))

        cb_grid = ctk.CTkFrame(charset_card, fg_color="transparent")
        cb_grid.pack(fill="x", padx=16, pady=4)
        cb_grid.columnconfigure(0, weight=1)
        cb_grid.columnconfigure(1, weight=1)

        self.var_upper = tk.BooleanVar(value=True)
        self.var_lower = tk.BooleanVar(value=True)
        self.var_numbers = tk.BooleanVar(value=True)
        self.var_symbols = tk.BooleanVar(value=True)
        self.var_ambiguous = tk.BooleanVar(value=False)

        cb1 = ctk.CTkCheckBox(cb_grid, text="Uppercase (A-Z)", variable=self.var_upper, command=self.generate_password)
        cb1.grid(row=0, column=0, sticky="w", pady=4)

        cb2 = ctk.CTkCheckBox(cb_grid, text="Lowercase (a-z)", variable=self.var_lower, command=self.generate_password)
        cb2.grid(row=0, column=1, sticky="w", pady=4)

        cb3 = ctk.CTkCheckBox(cb_grid, text="Numbers (0-9)", variable=self.var_numbers, command=self.generate_password)
        cb3.grid(row=1, column=0, sticky="w", pady=4)

        cb4 = ctk.CTkCheckBox(cb_grid, text="Symbols (!@#$)", variable=self.var_symbols, command=self.generate_password)
        cb4.grid(row=1, column=1, sticky="w", pady=4)

        cb5 = ctk.CTkCheckBox(
            charset_card,
            text="Exclude ambiguous characters (1, l, I, 0, O, |)",
            variable=self.var_ambiguous,
            command=self.generate_password
        )
        cb5.pack(anchor="w", padx=16, pady=(6, 14))

        # 3. Recent Passwords History Card
        history_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        history_card.pack(fill="x", padx=4, pady=(0, 8))

        hist_header = ctk.CTkFrame(history_card, fg_color="transparent")
        hist_header.pack(fill="x", padx=16, pady=(12, 6))

        ctk.CTkLabel(
            hist_header,
            text="Recent Generated Passwords (Session)",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        ).pack(side="left")

        ctk.CTkButton(
            hist_header,
            text="Clear History",
            width=90,
            height=26,
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            text_color="#f43f5e",
            hover_color=("gray80", "gray25"),
            command=self._clear_history
        ).pack(side="right")

        self.history_container = ctk.CTkFrame(history_card, fg_color="transparent")
        self.history_container.pack(fill="x", padx=16, pady=(0, 12))

    def _set_length(self, val):
        self.slider.set(val)
        self.length_val_label.configure(text=f"{val} chars")
        self.generate_password()

    def _on_slider_change(self, val):
        length = int(val)
        self.length_val_label.configure(text=f"{length} chars")
        self.generate_password()

    def _toggle_password_visibility(self):
        self.is_password_visible = not self.is_password_visible
        pwd = getattr(self, "current_password", "")
        if self.is_password_visible:
            self.password_entry.delete(0, "end")
            self.password_entry.insert(0, pwd)
            self.btn_toggle_eye.configure(text="👁")
        else:
            self.password_entry.delete(0, "end")
            self.password_entry.insert(0, "•" * len(pwd))
            self.btn_toggle_eye.configure(text="🔒")

    def generate_password(self):
        length = int(self.slider.get())

        pool = ""
        guaranteed = []

        chars_upper = UPPERCASE
        chars_lower = LOWERCASE
        chars_nums = NUMBERS
        chars_syms = SYMBOLS

        if self.var_ambiguous.get():
            chars_upper = "".join([c for c in chars_upper if c not in AMBIGUOUS_CHARS])
            chars_lower = "".join([c for c in chars_lower if c not in AMBIGUOUS_CHARS])
            chars_nums = "".join([c for c in chars_nums if c not in AMBIGUOUS_CHARS])
            chars_syms = "".join([c for c in chars_syms if c not in AMBIGUOUS_CHARS])

        if self.var_upper.get() and chars_upper:
            pool += chars_upper
            guaranteed.append(secrets.choice(chars_upper))
        if self.var_lower.get() and chars_lower:
            pool += chars_lower
            guaranteed.append(secrets.choice(chars_lower))
        if self.var_numbers.get() and chars_nums:
            pool += chars_nums
            guaranteed.append(secrets.choice(chars_nums))
        if self.var_symbols.get() and chars_syms:
            pool += chars_syms
            guaranteed.append(secrets.choice(chars_syms))

        # Fallback if nothing selected
        if not pool:
            pool = LOWERCASE + NUMBERS
            guaranteed.append(secrets.choice(pool))

        pwd_chars = list(guaranteed)
        while len(pwd_chars) < length:
            pwd_chars.append(secrets.choice(pool))

        if len(pwd_chars) > length:
            pwd_chars = pwd_chars[:length]

        # Fisher-Yates shuffle via secrets.randbelow
        for i in range(len(pwd_chars) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            pwd_chars[i], pwd_chars[j] = pwd_chars[j], pwd_chars[i]

        self.current_password = "".join(pwd_chars)

        # Update entry
        self.password_entry.delete(0, "end")
        if self.is_password_visible:
            self.password_entry.insert(0, self.current_password)
        else:
            self.password_entry.insert(0, "•" * len(self.current_password))

        # Evaluate strength
        self._evaluate_strength(self.current_password)

        # Add to history
        self._add_to_history(self.current_password)

    def _evaluate_strength(self, pwd):
        pool_size = 0
        if any(c.islower() for c in pwd): pool_size += 26
        if any(c.isupper() for c in pwd): pool_size += 26
        if any(c.isdigit() for c in pwd): pool_size += 10
        if any(c in SYMBOLS for c in pwd): pool_size += 32

        bits = int(len(pwd) * math.log2(max(pool_size, 1)))

        guesses_per_sec = 1e11  # 100 billion guesses per second
        seconds = (2 ** (bits - 1)) / guesses_per_sec if bits > 0 else 0

        if seconds < 1:
            crack_time = "Instant (< 1 sec)"
        elif seconds < 60:
            crack_time = f"{int(seconds)} seconds"
        elif seconds < 3600:
            crack_time = f"{int(seconds / 60)} minutes"
        elif seconds < 86400:
            crack_time = f"{int(seconds / 3600)} hours"
        elif seconds < 31536000:
            crack_time = f"{int(seconds / 86400)} days"
        elif seconds < 31536000 * 1000:
            crack_time = f"{int(seconds / 31536000)} years"
        else:
            crack_time = "Centuries / Decillions of years"

        if bits >= 90 and len(pwd) >= 14:
            tier = "Very Strong"
            color = "#10b981"
            pct = 1.0
        elif bits >= 65 and len(pwd) >= 12:
            tier = "Strong"
            color = "#3b82f6"
            pct = 0.75
        elif bits >= 45 and len(pwd) >= 10:
            tier = "Medium"
            color = "#f59e0b"
            pct = 0.50
        else:
            tier = "Weak"
            color = "#f43f5e"
            pct = 0.25

        self.entropy_label.configure(text=f"{bits} bits • {tier}", text_color=color)
        self.strength_bar.set(pct)
        self.strength_bar.configure(progress_color=color)
        self.crack_time_label.configure(
            text=f"Brute force resistance: {crack_time}  |  Entropy: ~{bits} bits"
        )

    def _copy_password(self):
        pwd = getattr(self, "current_password", "")
        if pwd:
            self.clipboard_clear()
            self.clipboard_append(pwd)
            self.update()
            self.btn_copy_pwd.configure(text="✓ Copied!", fg_color="#10b981")
            self.after(1400, lambda: self.btn_copy_pwd.configure(text="📋 Copy", fg_color="#6366f1"))

    def _add_to_history(self, pwd):
        if pwd in [item["pwd"] for item in self.password_history]:
            return
        t = datetime.datetime.now().strftime("%H:%M:%S")
        self.password_history.insert(0, {"pwd": pwd, "time": t})
        if len(self.password_history) > 6:
            self.password_history.pop()
        self._render_history()

    def _render_history(self):
        for widget in self.history_container.winfo_children():
            widget.destroy()

        for item in self.password_history:
            row = ctk.CTkFrame(self.history_container, fg_color=("gray80", "gray22"), corner_radius=6)
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row,
                text=item["time"],
                font=ctk.CTkFont(family="Segoe UI", size=10),
                text_color=("gray40", "gray60")
            ).pack(side="left", padx=(10, 8))

            ctk.CTkLabel(
                row,
                text=item["pwd"],
                font=ctk.CTkFont(family="Consolas", size=12)
            ).pack(side="left", padx=4)

            btn = ctk.CTkButton(
                row,
                text="Copy",
                width=54,
                height=22,
                font=ctk.CTkFont(size=10, weight="bold"),
                fg_color=("gray70", "gray30"),
                hover_color="#6366f1",
                command=lambda p=item["pwd"]: self._copy_text(p)
            )
            btn.pack(side="right", padx=8, pady=4)

    def _clear_history(self):
        self.password_history.clear()
        self._render_history()

    # -------------------------------------------------------------------------
    # TAB 2: GMAIL ALIAS & VARIANTS
    # -------------------------------------------------------------------------
    def _build_gmail_tab(self, parent):
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=8, pady=8)

        # 1. Explainer Banner
        banner = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        banner.pack(fill="x", padx=4, pady=(0, 14))

        banner_text = (
            "💡 Gmail Superpowers:\n"
            "• Dot (.) Invariance: Dots in username are ignored by Google (john.doe@gmail.com = johndoe@gmail.com)\n"
            "• Plus (+) Aliases: Append +tag to filter incoming messages (johndoe+netflix@gmail.com arrives in your main inbox)"
        )
        ctk.CTkLabel(
            banner,
            text=banner_text,
            justify="left",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=("gray30", "gray70")
        ).pack(anchor="w", padx=16, pady=12)

        # 2. Base Email Input Card
        base_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        base_card.pack(fill="x", padx=4, pady=(0, 14))

        ctk.CTkLabel(
            base_card,
            text="Base Gmail Address or Username",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        ).pack(anchor="w", padx=16, pady=(12, 6))

        base_input_row = ctk.CTkFrame(base_card, fg_color="transparent")
        base_input_row.pack(fill="x", padx=16, pady=(0, 12))

        self.gmail_entry = ctk.CTkEntry(
            base_input_row,
            placeholder_text="e.g. alexmorgan or alex.morgan@gmail.com",
            font=ctk.CTkFont(family="Consolas", size=14),
            height=38
        )
        self.gmail_entry.insert(0, "alexmorgan")
        self.gmail_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkLabel(
            base_input_row,
            text="@gmail.com",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color="#06b6d4"
        ).pack(side="left")

        # 3. Generator Controls Tabview (Plus Aliases vs Dot Variants vs Hybrid)
        gen_subtabs = ctk.CTkTabview(scroll_frame, corner_radius=12)
        gen_subtabs.pack(fill="x", padx=4, pady=(0, 14))

        tab_plus = gen_subtabs.add("Plus (+) Aliases")
        tab_dots = gen_subtabs.add("Dot (.) Matrix Variants")
        tab_hybrid = gen_subtabs.add("Hybrid (Dots + Tag)")

        # Subtab: Plus Aliases
        plus_row = ctk.CTkFrame(tab_plus, fg_color="transparent")
        plus_row.pack(fill="x", pady=8)

        ctk.CTkLabel(plus_row, text="+", font=ctk.CTkFont(size=18, weight="bold"), text_color="#10b981").pack(side="left", padx=(0, 4))
        self.plus_tag_entry = ctk.CTkEntry(plus_row, placeholder_text="tag (e.g. netflix, shopping)", width=240, height=36)
        self.plus_tag_entry.insert(0, "netflix")
        self.plus_tag_entry.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            plus_row,
            text="Generate Alias",
            command=self.generate_single_tag,
            fg_color="#6366f1",
            hover_color="#4f46e5",
            height=36
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            plus_row,
            text="Generate 15 Top Services",
            command=self.generate_batch_aliases,
            fg_color=("gray75", "gray25"),
            hover_color=("gray65", "gray35"),
            height=36
        ).pack(side="left")

        # Quick preset tags row
        presets_frame = ctk.CTkFrame(tab_plus, fg_color="transparent")
        presets_frame.pack(fill="x", pady=(4, 8))
        ctk.CTkLabel(presets_frame, text="Quick tags:", font=ctk.CTkFont(size=11), text_color=("gray40", "gray60")).pack(side="left", padx=(0, 8))
        for tag in ["netflix", "amazon", "spotify", "shopping", "finance", "trial", "date"]:
            ctk.CTkButton(
                presets_frame,
                text=tag,
                width=50,
                height=24,
                font=ctk.CTkFont(size=11),
                fg_color=("gray80", "gray25"),
                hover_color="#6366f1",
                command=lambda t=tag: self._apply_tag_preset(t)
            ).pack(side="left", padx=2)

        # Subtab: Dot Variants
        dots_row = ctk.CTkFrame(tab_dots, fg_color="transparent")
        dots_row.pack(fill="x", pady=8)

        ctk.CTkLabel(dots_row, text="Quantity:").pack(side="left", padx=(0, 6))
        self.dot_count_menu = ctk.CTkOptionMenu(
            dots_row,
            values=["10", "25", "50", "100", "All (Max 256)"],
            width=130,
            height=36
        )
        self.dot_count_menu.set("25")
        self.dot_count_menu.pack(side="left", padx=(0, 16))

        ctk.CTkLabel(dots_row, text="Pattern:").pack(side="left", padx=(0, 6))
        self.dot_style_menu = ctk.CTkOptionMenu(
            dots_row,
            values=["Randomized", "Single Moving Dot", "Alternating Dots"],
            width=160,
            height=36
        )
        self.dot_style_menu.set("Randomized")
        self.dot_style_menu.pack(side="left", padx=(0, 16))

        ctk.CTkButton(
            dots_row,
            text="Generate Dot Matrix",
            command=self.generate_dot_variants,
            fg_color="#6366f1",
            hover_color="#4f46e5",
            height=36
        ).pack(side="left")

        # Subtab: Hybrid
        hybrid_row = ctk.CTkFrame(tab_hybrid, fg_color="transparent")
        hybrid_row.pack(fill="x", pady=8)

        ctk.CTkLabel(hybrid_row, text="+", font=ctk.CTkFont(size=18, weight="bold"), text_color="#10b981").pack(side="left", padx=(0, 4))
        self.hybrid_tag_entry = ctk.CTkEntry(hybrid_row, placeholder_text="tag (e.g. signup)", width=180, height=36)
        self.hybrid_tag_entry.insert(0, "signup")
        self.hybrid_tag_entry.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(hybrid_row, text="Count:").pack(side="left", padx=(0, 6))
        self.hybrid_count_menu = ctk.CTkOptionMenu(hybrid_row, values=["10", "20", "40"], width=90, height=36)
        self.hybrid_count_menu.set("20")
        self.hybrid_count_menu.pack(side="left", padx=(0, 16))

        ctk.CTkButton(
            hybrid_row,
            text="Generate Hybrid Matrix",
            command=self.generate_hybrid_variants,
            fg_color="#6366f1",
            hover_color="#4f46e5",
            height=36
        ).pack(side="left")

        # 4. Results List Card
        results_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        results_card.pack(fill="x", padx=4, pady=(0, 8))

        results_header = ctk.CTkFrame(results_card, fg_color="transparent")
        results_header.pack(fill="x", padx=16, pady=(12, 8))

        self.results_title_label = ctk.CTkLabel(
            results_header,
            text="Generated Addresses (0)",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        )
        self.results_title_label.pack(side="left")

        # Action buttons: search, copy all, export
        self.btn_export = ctk.CTkButton(
            results_header,
            text="💾 Export .TXT",
            width=100,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray25"),
            hover_color=("gray65", "gray35"),
            command=self._export_emails_txt
        )
        self.btn_export.pack(side="right", padx=(6, 0))

        self.btn_copy_all = ctk.CTkButton(
            results_header,
            text="📋 Copy All",
            width=90,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5",
            command=self._copy_all_emails
        )
        self.btn_copy_all.pack(side="right", padx=(6, 0))

        self.filter_entry = ctk.CTkEntry(
            results_header,
            placeholder_text="Filter...",
            width=130,
            height=28,
            font=ctk.CTkFont(size=11)
        )
        self.filter_entry.pack(side="right", padx=(6, 0))
        self.filter_entry.bind("<KeyRelease>", lambda e: self._render_emails_list())

        self.emails_container = ctk.CTkFrame(results_card, fg_color="transparent")
        self.emails_container.pack(fill="x", padx=16, pady=(0, 12))

    def _clean_base_username(self):
        raw = self.gmail_entry.get().strip().lower()
        if "@" in raw:
            raw = raw.split("@")[0]
        # Remove existing dots and invalid characters
        raw = raw.replace(".", "")
        clean = "".join([c for c in raw if c.isalnum()])
        return clean or "user"

    def _apply_tag_preset(self, tag):
        if tag == "date":
            now = datetime.datetime.now()
            tag = f"{now.year}.{now.month:02d}"
        self.plus_tag_entry.delete(0, "end")
        self.plus_tag_entry.insert(0, tag)
        self.generate_single_tag()

    def generate_single_tag(self):
        base = self._clean_base_username()
        tag = self.plus_tag_entry.get().strip().lower().replace(" ", "")
        email = f"{base}+{tag}@gmail.com" if tag else f"{base}@gmail.com"
        self.generated_emails = [email]
        self._render_emails_list()

    def generate_batch_aliases(self):
        base = self._clean_base_username()
        self.generated_emails = [f"{base}+{s}@gmail.com" for s in PRESET_SERVICES]
        self._render_emails_list()

    def generate_dot_variants(self):
        base = self._clean_base_username()
        chars = list(base)
        n = len(chars)

        if n < 2:
            self.generated_emails = [f"{base}@gmail.com"]
            self._render_emails_list()
            return

        style = self.dot_style_menu.get()
        count_opt = self.dot_count_menu.get()
        email_set = set()
        email_set.add(f"{base}@gmail.com")

        if style == "Single Moving Dot":
            for i in range(1, n):
                v = "".join(chars[:i]) + "." + "".join(chars[i:])
                email_set.add(f"{v}@gmail.com")
        elif style == "Alternating Dots":
            email_set.add(f"{'.'.join(chars)}@gmail.com")
            alt1 = "".join([chars[i] + ("." if i % 2 == 0 and i < n - 1 else "") for i in range(n)])
            email_set.add(f"{alt1}@gmail.com")
        elif count_opt.startswith("All") and n - 1 <= 10:
            total = min(2 ** (n - 1), 256)
            for mask in range(total):
                v = ""
                for i in range(n):
                    v += chars[i]
                    if i < n - 1 and (mask & (1 << i)):
                        v += "."
                email_set.add(f"{v}@gmail.com")
        else:
            target = 50 if count_opt.startswith("All") else int(count_opt)
            attempts = 0
            while len(email_set) < target and attempts < target * 30:
                attempts += 1
                v = ""
                for i in range(n):
                    v += chars[i]
                    if i < n - 1 and secrets.randbelow(100) < 40:
                        v += "."
                email_set.add(f"{v}@gmail.com")

        self.generated_emails = list(email_set)
        self._render_emails_list()

    def generate_hybrid_variants(self):
        base = self._clean_base_username()
        chars = list(base)
        n = len(chars)
        tag = self.hybrid_tag_entry.get().strip().lower() or "signup"
        count = int(self.hybrid_count_menu.get())

        email_set = set()
        attempts = 0
        while len(email_set) < count and attempts < count * 30:
            attempts += 1
            v = ""
            for i in range(n):
                v += chars[i]
                if i < n - 1 and secrets.randbelow(100) < 45:
                    v += "."
            email_set.add(f"{v}+{tag}@gmail.com")

        self.generated_emails = list(email_set)
        self._render_emails_list()

    def _render_emails_list(self):
        for widget in self.emails_container.winfo_children():
            widget.destroy()

        q = self.filter_entry.get().strip().lower() if hasattr(self, "filter_entry") else ""
        filtered = [e for e in self.generated_emails if q in e.lower()]

        self.results_title_label.configure(text=f"Generated Addresses ({len(filtered)})")

        if not filtered:
            ctk.CTkLabel(
                self.emails_container,
                text="No addresses match. Click a generate button above!",
                text_color=("gray40", "gray60")
            ).pack(pady=16)
            return

        display_max = min(len(filtered), 60)
        for i in range(display_max):
            email = filtered[i]
            row = ctk.CTkFrame(self.emails_container, fg_color=("gray80", "gray22"), corner_radius=6)
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row,
                text=email,
                font=ctk.CTkFont(family="Consolas", size=12)
            ).pack(side="left", padx=12, pady=6)

            btn = ctk.CTkButton(
                row,
                text="Copy",
                width=54,
                height=24,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=("gray70", "gray30"),
                hover_color="#6366f1",
                command=lambda e=email: self._copy_text(e)
            )
            btn.pack(side="right", padx=8, pady=4)

        if len(filtered) > display_max:
            ctk.CTkLabel(
                self.emails_container,
                text=f"... and {len(filtered) - display_max} more (all included when copying or exporting)",
                font=ctk.CTkFont(size=11),
                text_color=("gray40", "gray60")
            ).pack(pady=6)

    def _copy_all_emails(self):
        q = self.filter_entry.get().strip().lower()
        filtered = [e for e in self.generated_emails if q in e.lower()]
        if not filtered:
            return
        text = "\n".join(filtered)
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        self.btn_copy_all.configure(text="✓ Copied!", fg_color="#10b981")
        self.after(1400, lambda: self.btn_copy_all.configure(text="📋 Copy All", fg_color="#6366f1"))

    def _export_emails_txt(self):
        q = self.filter_entry.get().strip().lower()
        filtered = [e for e in self.generated_emails if q in e.lower()]
        if not filtered:
            messagebox.showinfo("Export", "No emails to export.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")],
            initialfile=f"gmail_aliases_{self._clean_base_username()}.txt"
        )
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(filtered))
            messagebox.showinfo("Export Successful", f"Saved {len(filtered)} addresses to:\n{filepath}")

    # -------------------------------------------------------------------------
    # TAB 3: QUICK ACCOUNT KIT
    # -------------------------------------------------------------------------
    def _build_kit_tab(self, parent):
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=8, pady=8)

        intro_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        intro_card.pack(fill="x", padx=4, pady=(0, 14))

        ctk.CTkLabel(
            intro_card,
            text="Instant Account Registration Kit",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold")
        ).pack(anchor="w", padx=16, pady=(12, 2))

        ctk.CTkLabel(
            intro_card,
            text="Generate a paired disposable alias and military-grade password in 1-click for signing up on any new website.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=("gray40", "gray60")
        ).pack(anchor="w", padx=16, pady=(0, 12))

        # Inputs row
        cfg_card = ctk.CTkFrame(scroll_frame, corner_radius=12, fg_color=("gray85", "gray17"))
        cfg_card.pack(fill="x", padx=4, pady=(0, 14))

        cfg_row = ctk.CTkFrame(cfg_card, fg_color="transparent")
        cfg_row.pack(fill="x", padx=16, pady=16)

        ctk.CTkLabel(cfg_row, text="Website / Service:").pack(side="left", padx=(0, 6))
        self.kit_service_entry = ctk.CTkEntry(cfg_row, placeholder_text="e.g. GitHub, Reddit", width=180)
        self.kit_service_entry.insert(0, "GitHub")
        self.kit_service_entry.pack(side="left", padx=(0, 16))

        ctk.CTkLabel(cfg_row, text="Base Gmail:").pack(side="left", padx=(0, 6))
        self.kit_email_entry = ctk.CTkEntry(cfg_row, placeholder_text="e.g. alexmorgan", width=180)
        self.kit_email_entry.insert(0, "alexmorgan")
        self.kit_email_entry.pack(side="left", padx=(0, 16))

        ctk.CTkButton(
            cfg_row,
            text="⚡ Generate Kit",
            command=self.generate_kit,
            fg_color="#6366f1",
            hover_color="#4f46e5",
            height=36,
            font=ctk.CTkFont(weight="bold")
        ).pack(side="left")

        # Output Cards
        out_cards = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        out_cards.pack(fill="x", padx=4, pady=(0, 14))
        out_cards.columnconfigure(0, weight=1)
        out_cards.columnconfigure(1, weight=1)

        # Email Output Card
        email_box = ctk.CTkFrame(out_cards, corner_radius=12, fg_color=("gray85", "gray17"))
        email_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(email_box, text="SIGN-UP ALIAS EMAIL", font=ctk.CTkFont(size=11, weight="bold"), text_color=("gray40", "gray60")).pack(anchor="w", padx=16, pady=(12, 4))
        
        self.kit_email_label = ctk.CTkLabel(
            email_box,
            text="",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color="#06b6d4"
        )
        self.kit_email_label.pack(anchor="w", padx=16, pady=6)

        self.btn_copy_kit_email = ctk.CTkButton(
            email_box,
            text="📋 Copy Email",
            command=lambda: self._copy_text(self.kit_email_label.cget("text"), self.btn_copy_kit_email),
            fg_color=("gray75", "gray25"),
            hover_color="#6366f1"
        )
        self.btn_copy_kit_email.pack(anchor="w", padx=16, pady=(4, 12))

        # Password Output Card
        pass_box = ctk.CTkFrame(out_cards, corner_radius=12, fg_color=("gray85", "gray17"))
        pass_box.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(pass_box, text="20-CHAR UNIQUE PASSWORD", font=ctk.CTkFont(size=11, weight="bold"), text_color=("gray40", "gray60")).pack(anchor="w", padx=16, pady=(12, 4))

        self.kit_pass_label = ctk.CTkLabel(
            pass_box,
            text="",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color="#10b981"
        )
        self.kit_pass_label.pack(anchor="w", padx=16, pady=6)

        pass_btns = ctk.CTkFrame(pass_box, fg_color="transparent")
        pass_btns.pack(anchor="w", padx=16, pady=(4, 12))

        self.btn_kit_eye = ctk.CTkButton(
            pass_btns,
            text="👁",
            width=36,
            fg_color=("gray75", "gray25"),
            hover_color=("gray65", "gray35"),
            command=self._toggle_kit_pass_visibility
        )
        self.btn_kit_eye.pack(side="left", padx=(0, 8))

        self.btn_copy_kit_pwd = ctk.CTkButton(
            pass_btns,
            text="📋 Copy Password",
            command=lambda: self._copy_text(self.kit_password, self.btn_copy_kit_pwd),
            fg_color=("gray75", "gray25"),
            hover_color="#6366f1"
        )
        self.btn_copy_kit_pwd.pack(side="left")

        # Copy Both Big Button
        self.btn_copy_both = ctk.CTkButton(
            scroll_frame,
            text="📋 Copy Both (Email & Password)",
            command=self._copy_kit_both,
            height=46,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            fg_color="#6366f1",
            hover_color="#4f46e5"
        )
        self.btn_copy_both.pack(fill="x", padx=4, pady=8)

    def generate_kit(self):
        service = self.kit_service_entry.get().strip().lower().replace(" ", "") or "account"
        raw_email = self.kit_email_entry.get().strip().lower()
        if "@" in raw_email:
            raw_email = raw_email.split("@")[0]
        base = raw_email.replace(".", "")
        base = "".join([c for c in base if c.isalnum()]) or "user"

        email = f"{base}+{service}@gmail.com"
        self.kit_email_label.configure(text=email)

        # 20-char high-entropy password
        pool = UPPERCASE + LOWERCASE + NUMBERS + SYMBOLS
        pwd = [
            secrets.choice(UPPERCASE),
            secrets.choice(LOWERCASE),
            secrets.choice(NUMBERS),
            secrets.choice(SYMBOLS)
        ]
        while len(pwd) < 20:
            pwd.append(secrets.choice(pool))

        for i in range(len(pwd) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            pwd[i], pwd[j] = pwd[j], pwd[i]

        self.kit_password = "".join(pwd)
        self._update_kit_pass_label()

    def _toggle_kit_pass_visibility(self):
        self.is_kit_pass_visible = not self.is_kit_pass_visible
        self._update_kit_pass_label()

    def _update_kit_pass_label(self):
        if self.is_kit_pass_visible:
            self.kit_pass_label.configure(text=self.kit_password)
            self.btn_kit_eye.configure(text="🔒")
        else:
            self.kit_pass_label.configure(text="•" * len(self.kit_password))
            self.btn_kit_eye.configure(text="👁")

    def _copy_kit_both(self):
        email = self.kit_email_label.cget("text")
        service = self.kit_service_entry.get().strip() or "Service"
        text = f"Service: {service}\nEmail: {email}\nPassword: {self.kit_password}"
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        self.btn_copy_both.configure(text="✓ Copied Both to Clipboard!", fg_color="#10b981")
        self.after(1400, lambda: self.btn_copy_both.configure(text="📋 Copy Both (Email & Password)", fg_color="#6366f1"))

    # -------------------------------------------------------------------------
    # Helper: Copy Text
    # -------------------------------------------------------------------------
    def _copy_text(self, text, button_widget=None):
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        if button_widget:
            orig = button_widget.cget("text")
            button_widget.configure(text="✓ Copied!", fg_color="#10b981")
            self.after(1200, lambda: button_widget.configure(text=orig, fg_color=("gray75", "gray25")))


def main():
    app = CipherMailApp()
    app.mainloop()


if __name__ == "__main__":
    main()
