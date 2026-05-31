"""
Online Voting System - Secure Digital Ballot
Architect: Rana Mubashir Iqbal
Visual Language: Formal Minimalist / High-Contrast Deep-Green / Lethal Precision UI
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import json
import os
import random
import string
from datetime import datetime

# ─────────────────────────────────────────────
#  CONSTANTS & COLOR PALETTE
# ─────────────────────────────────────────────
DEEP_GREEN    = "#004120"
MUTED_GREEN   = "#115730"
MINT_TINT     = "#f4fbf7"
PURE_WHITE    = "#FFFFFF"
SLATE_BORDER  = "#C8D9CC"
TEXT_DARK     = "#0a1f0e"
TEXT_MID      = "#2d5a3a"
GOLD_ACCENT   = "#b8860b"
ERROR_RED     = "#8b0000"
SHADOW_GREEN  = "#001a0a"

# ─────────────────────────────────────────────
#  FILE PATHS
# ─────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
VOTERS_FILE = os.path.join(BASE_DIR, "voters_db.csv")
BALLOT_FILE = os.path.join(BASE_DIR, "ballot_box.json")
AUDIT_FILE  = os.path.join(BASE_DIR, "audit_log.txt")

# ─────────────────────────────────────────────
#  DEFAULT DATA
# ─────────────────────────────────────────────
DEFAULT_VOTERS = [
    {"voter_id": "35201-1234567-1", "full_name": "Ahmed Khan",        "has_voted": "False"},
    {"voter_id": "35201-2345678-2", "full_name": "Fatima Malik",      "has_voted": "False"},
    {"voter_id": "35201-3456789-3", "full_name": "Usman Tariq",       "has_voted": "False"},
    {"voter_id": "35201-4567890-4", "full_name": "Ayesha Siddiqui",   "has_voted": "False"},
    {"voter_id": "35201-5678901-5", "full_name": "Bilal Hussain",     "has_voted": "False"},
    {"voter_id": "ADMIN-00000000-0","full_name": "Election Admin",     "has_voted": "False"},
]

DEFAULT_BALLOT = {
    "candidates": {
        "Justice & Development Alliance":  0,
        "National Progressive Front":      0,
        "Independent Solidarity Bloc":     0,
    },
    "total_cast_ballots": 0
}

CANDIDATE_SYMBOLS = {
    "Justice & Development Alliance": "⚖",
    "National Progressive Front":     "☽",
    "Independent Solidarity Bloc":    "🦅",
}

ADMIN_ID  = "ADMIN-00000000-0"
ADMIN_KEY = "ADMIN@2026"


# ══════════════════════════════════════════════════════════════════════════════
#  DATA LAYER
# ══════════════════════════════════════════════════════════════════════════════
def ensure_files():
    if not os.path.exists(VOTERS_FILE):
        with open(VOTERS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["voter_id","full_name","has_voted"])
            writer.writeheader()
            writer.writerows(DEFAULT_VOTERS)

    if not os.path.exists(BALLOT_FILE):
        with open(BALLOT_FILE, "w") as f:
            json.dump(DEFAULT_BALLOT, f, indent=2)


def load_voters():
    voters = {}
    try:
        with open(VOTERS_FILE, newline="") as f:
            for row in csv.DictReader(f):
                voters[row["voter_id"].strip()] = {
                    "full_name": row["full_name"],
                    "has_voted": row["has_voted"] == "True"
                }
    except Exception:
        pass
    return voters


def save_voters(voters):
    try:
        with open(VOTERS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["voter_id","full_name","has_voted"])
            writer.writeheader()
            for vid, data in voters.items():
                writer.writerow({"voter_id": vid,
                                 "full_name": data["full_name"],
                                 "has_voted": str(data["has_voted"])})
    except Exception as e:
        messagebox.showerror("File Error", f"Could not save voter data:\n{e}")


def load_ballot():
    try:
        with open(BALLOT_FILE) as f:
            return json.load(f)
    except Exception:
        return dict(DEFAULT_BALLOT)


def save_ballot(ballot):
    try:
        with open(BALLOT_FILE, "w") as f:
            json.dump(ballot, f, indent=2)
    except Exception as e:
        messagebox.showerror("File Error", f"Could not save ballot:\n{e}")


def write_audit(entry: str):
    try:
        with open(AUDIT_FILE, "a") as f:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{ts}] {entry}\n")
    except Exception:
        pass


def generate_session_id():
    return "#" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def make_separator(parent, color=SLATE_BORDER, pady=8):
    frm = tk.Frame(parent, bg=color, height=1)
    frm.pack(fill="x", padx=20, pady=pady)


def section_label(parent, text, size=9, color=TEXT_MID):
    lbl = tk.Label(parent, text=text, font=("Courier New", size, "bold"),
                   bg=MINT_TINT, fg=color, anchor="w")
    lbl.pack(fill="x", padx=28, pady=(6, 0))


# ══════════════════════════════════════════════════════════════════════════════
#  PAKISTANI FLAG CANVAS WIDGET
# ══════════════════════════════════════════════════════════════════════════════
def draw_pakistan_flag(parent, width=72, height=48):
    """
    Draws the Pakistani flag programmatically using Tkinter Canvas.
    - White band on left  (1/4 width)
    - Deep green on right (3/4 width)
    - White crescent + star on green portion
    """
    canvas = tk.Canvas(parent, width=width, height=height,
                       bg=DEEP_GREEN, highlightthickness=1,
                       highlightbackground=MUTED_GREEN)

    # White band (left 1/4)
    white_w = width // 4
    canvas.create_rectangle(0, 0, white_w, height, fill=PURE_WHITE, outline="")

    # Green body
    canvas.create_rectangle(white_w, 0, width, height, fill=DEEP_GREEN, outline="")

    # --- Crescent (two overlapping circles) ---
    cx = white_w + (width - white_w) * 0.46
    cy = height / 2
    r  = height * 0.32

    # Outer white circle
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                       fill=PURE_WHITE, outline="")
    # Offset mask circle (creates crescent)
    canvas.create_oval(cx - r + r * 0.55, cy - r,
                       cx + r + r * 0.55, cy + r,
                       fill=DEEP_GREEN, outline="")

    # --- Five-pointed star (small, upper-right of crescent) ---
    import math
    sx = cx + r * 0.42
    sy = cy - r * 0.60
    sr = height * 0.085
    points = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        rad = sr if i % 2 == 0 else sr * 0.42
        points += [sx + rad * math.cos(angle), sy + rad * math.sin(angle)]
    canvas.create_polygon(points, fill=PURE_WHITE, outline="")

    return canvas


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION CLASS
# ══════════════════════════════════════════════════════════════════════════════
class OnlineVotingApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("National Online Voting Terminal  ·  v1.0")
        self.root.geometry("780x620")
        self.root.resizable(False, False)
        self.root.configure(bg=MINT_TINT)

        # Center on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - 780) // 2
        y = (self.root.winfo_screenheight() - 620) // 2
        self.root.geometry(f"780x620+{x}+{y}")

        # State
        self.current_voter_id   = None
        self.current_voter_name = None
        self.session_id         = None
        self.selected_candidate = tk.StringVar(value="")

        ensure_files()
        self._configure_styles()
        self._build_header()
        self._build_body_frame()
        self.show_verification_screen()

    # ──────────────────────────────────────────
    #  STYLES
    # ──────────────────────────────────────────
    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame",      background=MINT_TINT)
        style.configure("TLabel",      background=MINT_TINT,  foreground=TEXT_DARK,
                        font=("Courier New", 10))
        style.configure("Header.TLabel", background=DEEP_GREEN, foreground=PURE_WHITE,
                        font=("Courier New", 11, "bold"))
        style.configure("Action.TButton",
                        background=DEEP_GREEN, foreground=PURE_WHITE,
                        font=("Courier New", 10, "bold"),
                        padding=(14, 8), relief="flat", borderwidth=0)
        style.map("Action.TButton",
                  background=[("active", MUTED_GREEN), ("pressed", SHADOW_GREEN)])
        style.configure("Danger.TButton",
                        background=ERROR_RED, foreground=PURE_WHITE,
                        font=("Courier New", 9, "bold"),
                        padding=(10, 6), relief="flat")
        style.map("Danger.TButton",
                  background=[("active", "#6b0000")])
        style.configure("Card.TFrame",
                        background=PURE_WHITE, relief="flat")

    # ──────────────────────────────────────────
    #  HEADER BAR
    # ──────────────────────────────────────────
    def _build_header(self):
        bar = tk.Frame(self.root, bg=DEEP_GREEN, height=70)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        # Flag
        flag = draw_pakistan_flag(bar, width=80, height=52)
        flag.pack(side="left", padx=(14, 0), pady=9)

        # Title block
        title_frame = tk.Frame(bar, bg=DEEP_GREEN)
        title_frame.pack(side="left", padx=14)

        tk.Label(title_frame,
                 text="NATIONAL ELECTION COMMISSION",
                 font=("Courier New", 13, "bold"),
                 bg=DEEP_GREEN, fg=PURE_WHITE).pack(anchor="w")
        tk.Label(title_frame,
                 text="SECURE DIGITAL BALLOT TERMINAL  ·  ISLAMABAD",
                 font=("Courier New", 8),
                 bg=DEEP_GREEN, fg="#7fc99e").pack(anchor="w")

        # Version badge
        badge = tk.Label(bar, text=" v1.0 ", font=("Courier New", 8, "bold"),
                         bg=MUTED_GREEN, fg=PURE_WHITE, padx=6, pady=2)
        badge.pack(side="right", padx=16, pady=22)

        # Green divider line
        tk.Frame(self.root, bg=GOLD_ACCENT, height=2).pack(fill="x")

    # ──────────────────────────────────────────
    #  BODY FRAME (swappable content area)
    # ──────────────────────────────────────────
    def _build_body_frame(self):
        self.body = tk.Frame(self.root, bg=MINT_TINT)
        self.body.pack(fill="both", expand=True)

    def _clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

    # ══════════════════════════════════════════
    #  SCREEN 1 — VERIFICATION TERMINAL
    # ══════════════════════════════════════════
    def show_verification_screen(self):
        self._clear_body()

        # ── top notice ──
        notice = tk.Frame(self.body, bg="#e8f5ee", bd=0)
        notice.pack(fill="x", padx=24, pady=(18, 0))
        tk.Label(notice,
                 text="⚠  System logging is active. Unauthorized voting attempts are recorded.",
                 font=("Courier New", 8), bg="#e8f5ee", fg=TEXT_MID,
                 anchor="w").pack(fill="x", padx=10, pady=6)

        # ── card ──
        card = tk.Frame(self.body, bg=PURE_WHITE,
                        highlightbackground=SLATE_BORDER,
                        highlightthickness=1)
        card.pack(padx=60, pady=20, fill="x")

        tk.Label(card,
                 text="GATEWAY IDENTITY VERIFICATION TERMINAL",
                 font=("Courier New", 12, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(22, 4))
        tk.Label(card,
                 text="Enter your registered CNIC / Voter ID to proceed",
                 font=("Courier New", 9), bg=PURE_WHITE, fg=TEXT_MID).pack(pady=(0, 18))

        make_separator(card, color=SLATE_BORDER, pady=0)

        # Entry
        entry_frame = tk.Frame(card, bg=PURE_WHITE)
        entry_frame.pack(padx=40, pady=18, fill="x")

        tk.Label(entry_frame,
                 text="REGISTRATION NUMBER / CNIC:",
                 font=("Courier New", 9, "bold"),
                 bg=PURE_WHITE, fg=TEXT_MID, anchor="w").pack(fill="x")

        self.id_entry = tk.Entry(entry_frame,
                                  font=("Courier New", 13),
                                  bg=PURE_WHITE,
                                  fg=DEEP_GREEN,
                                  insertbackground=DEEP_GREEN,
                                  relief="solid", bd=1,
                                  highlightthickness=2,
                                  highlightbackground=SLATE_BORDER,
                                  highlightcolor=MUTED_GREEN,
                                  width=34)
        self.id_entry.pack(fill="x", ipady=8, pady=(6, 0))
        self.id_entry.focus()
        self.id_entry.bind("<Return>", lambda e: self._verify_voter())

        # Buttons
        btn_row = tk.Frame(card, bg=PURE_WHITE)
        btn_row.pack(padx=40, pady=(12, 24), fill="x")

        proceed_btn = ttk.Button(btn_row, text="PROCEED TO AUDITED BALLOT ›",
                                  style="Action.TButton",
                                  command=self._verify_voter)
        proceed_btn.pack(side="left")

        reset_btn = ttk.Button(btn_row, text="RESET",
                                style="Danger.TButton",
                                command=lambda: self.id_entry.delete(0, "end"))
        reset_btn.pack(side="left", padx=(10, 0))

        # ── status label ──
        self.status_var = tk.StringVar(value="")
        self.status_lbl = tk.Label(self.body,
                                    textvariable=self.status_var,
                                    font=("Courier New", 9),
                                    bg=MINT_TINT, fg=ERROR_RED, wraplength=640)
        self.status_lbl.pack(pady=4)

        # ── admin hint ──
        hint = tk.Label(self.body,
                        text="[ Administrator: use ID  ADMIN-00000000-0  to access system controls ]",
                        font=("Courier New", 8), bg=MINT_TINT, fg="#aaaaaa")
        hint.pack(side="bottom", pady=14)

    def _verify_voter(self):
        vid = self.id_entry.get().strip()
        if not vid:
            self.status_var.set("⚠  Please enter a valid registration number.")
            return

        write_audit(f"VERIFICATION ATTEMPT | ID: {vid}")

        # Admin route
        if vid == ADMIN_ID:
            self._ask_admin_password()
            return

        voters = load_voters()
        if vid not in voters:
            self.status_var.set(f"✗  ID '{vid}' is not registered in the voter database.")
            write_audit(f"REJECTED (unknown ID) | {vid}")
            return

        voter = voters[vid]
        if voter["has_voted"]:
            self.status_var.set(f"✗  Voter '{voter['full_name']}' has already cast a ballot. Transaction aborted.")
            write_audit(f"REJECTED (already voted) | {vid}")
            return

        self.current_voter_id   = vid
        self.current_voter_name = voter["full_name"]
        self.session_id         = generate_session_id()
        write_audit(f"VERIFIED | {vid} | {voter['full_name']} | Session {self.session_id}")
        self.show_ballot_screen()

    def _ask_admin_password(self):
        win = tk.Toplevel(self.root)
        win.title("Admin Authentication")
        win.geometry("400x200")
        win.configure(bg=MINT_TINT)
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text="ADMINISTRATOR ACCESS",
                 font=("Courier New", 12, "bold"),
                 bg=MINT_TINT, fg=DEEP_GREEN).pack(pady=(20, 4))
        tk.Label(win, text="Enter administrator passphrase:",
                 font=("Courier New", 9), bg=MINT_TINT, fg=TEXT_MID).pack()

        pw_entry = tk.Entry(win, show="*", font=("Courier New", 12),
                            bg=PURE_WHITE, fg=DEEP_GREEN,
                            insertbackground=DEEP_GREEN,
                            relief="solid", bd=1, width=28)
        pw_entry.pack(pady=10, ipady=6)
        pw_entry.focus()

        def check():
            if pw_entry.get() == ADMIN_KEY:
                win.destroy()
                write_audit("ADMIN LOGIN SUCCESS")
                self.show_admin_screen()
            else:
                messagebox.showerror("Access Denied", "Incorrect passphrase.", parent=win)
                write_audit("ADMIN LOGIN FAILED")

        pw_entry.bind("<Return>", lambda e: check())
        ttk.Button(win, text="AUTHENTICATE", style="Action.TButton",
                   command=check).pack()

    # ══════════════════════════════════════════
    #  SCREEN 2 — BALLOT CASTING MATRIX
    # ══════════════════════════════════════════
    def show_ballot_screen(self):
        self._clear_body()

        # ── session bar ──
        sbar = tk.Frame(self.body, bg="#e8f5ee", highlightbackground=SLATE_BORDER, highlightthickness=1)
        sbar.pack(fill="x", padx=24, pady=(14, 0))

        tk.Label(sbar, text=f"SECURE BALLOT SESSION: {self.session_id}",
                 font=("Courier New", 9, "bold"),
                 bg="#e8f5ee", fg=DEEP_GREEN).pack(side="left", padx=12, pady=7)
        tk.Label(sbar, text=f"Voter: {self.current_voter_name}",
                 font=("Courier New", 9),
                 bg="#e8f5ee", fg=TEXT_MID).pack(side="left", padx=6)

        ttk.Button(sbar, text="[ LOGOUT ]",
                   style="Danger.TButton",
                   command=self._logout).pack(side="right", padx=10, pady=5)

        # ── card ──
        card = tk.Frame(self.body, bg=PURE_WHITE,
                        highlightbackground=SLATE_BORDER, highlightthickness=1)
        card.pack(padx=40, pady=14, fill="both", expand=True)

        tk.Label(card, text="CHOOSE AN OFFICIAL CANDIDATE",
                 font=("Courier New", 13, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(20, 4))
        tk.Label(card, text="Select exactly one candidate. Your vote is secret and irrevocable.",
                 font=("Courier New", 8), bg=PURE_WHITE, fg=TEXT_MID).pack(pady=(0, 10))

        make_separator(card, color=SLATE_BORDER, pady=0)

        ballot = load_ballot()
        candidates = list(ballot["candidates"].keys())

        self.selected_candidate.set("")
        self._radio_buttons = []

        for i, candidate in enumerate(candidates):
            row = tk.Frame(card, bg=PURE_WHITE, cursor="hand2")
            row.pack(fill="x", padx=30, pady=4)

            rb = tk.Radiobutton(
                row,
                variable=self.selected_candidate,
                value=candidate,
                bg=PURE_WHITE,
                activebackground=PURE_WHITE,
                selectcolor=PURE_WHITE,
                highlightthickness=0,
                command=lambda r=row: self._highlight_selection(r)
            )
            rb.pack(side="left")

            symbol = CANDIDATE_SYMBOLS.get(candidate, "●")

            info_frame = tk.Frame(row, bg=PURE_WHITE)
            info_frame.pack(side="left", fill="x", expand=True, padx=6)

            tk.Label(info_frame,
                     text=f"CANDIDATE 0{i+1}:  {candidate.upper()}",
                     font=("Courier New", 11, "bold"),
                     bg=PURE_WHITE, fg=DEEP_GREEN, anchor="w").pack(fill="x")
            tk.Label(info_frame,
                     text=f"Electoral Symbol:  {symbol}",
                     font=("Courier New", 9),
                     bg=PURE_WHITE, fg=TEXT_MID, anchor="w").pack(fill="x")

            self._radio_buttons.append((rb, row))

            if i < len(candidates) - 1:
                make_separator(card, color=SLATE_BORDER, pady=2)

        make_separator(card, color=DEEP_GREEN, pady=6)

        cast_btn = ttk.Button(card, text="✦  CAST OFFICIAL SECRET VOTE",
                               style="Action.TButton",
                               command=self._cast_vote)
        cast_btn.pack(pady=(0, 20), ipadx=20, ipady=4)

    def _highlight_selection(self, selected_row):
        for _, row in self._radio_buttons:
            row.configure(bg=PURE_WHITE)
            for child in row.winfo_children():
                try:
                    child.configure(bg=PURE_WHITE)
                    for sub in child.winfo_children():
                        try:
                            sub.configure(bg=PURE_WHITE)
                        except Exception:
                            pass
                except Exception:
                    pass
        selected_row.configure(bg="#e8f5ee")
        for child in selected_row.winfo_children():
            try:
                child.configure(bg="#e8f5ee")
                for sub in child.winfo_children():
                    try:
                        sub.configure(bg="#e8f5ee")
                    except Exception:
                        pass
            except Exception:
                pass

    def _cast_vote(self):
        choice = self.selected_candidate.get()
        if not choice:
            messagebox.showwarning("No Selection",
                                   "Please select a candidate before casting your vote.",
                                   parent=self.root)
            return

        confirmed = messagebox.askyesno(
            "Confirm Your Vote",
            f"You are about to cast your vote for:\n\n"
            f"  {choice}\n\n"
            f"This action is FINAL and IRREVERSIBLE.\n\nProceed?",
            parent=self.root
        )
        if not confirmed:
            return

        # Update ballot
        ballot = load_ballot()
        if choice not in ballot["candidates"]:
            ballot["candidates"][choice] = 0
        ballot["candidates"][choice] += 1
        ballot["total_cast_ballots"] += 1
        save_ballot(ballot)

        # Lock voter
        voters = load_voters()
        if self.current_voter_id in voters:
            voters[self.current_voter_id]["has_voted"] = True
        save_voters(voters)

        write_audit(f"VOTE CAST | Session {self.session_id} | Candidate: [BLIND - SEALED]")

        self.show_confirmation_screen()

    # ══════════════════════════════════════════
    #  SCREEN 3 — VOTE CONFIRMATION
    # ══════════════════════════════════════════
    def show_confirmation_screen(self):
        self._clear_body()

        card = tk.Frame(self.body, bg=PURE_WHITE,
                        highlightbackground=DEEP_GREEN, highlightthickness=2)
        card.place(relx=0.5, rely=0.5, anchor="center", width=540, height=340)

        # Big checkmark
        tk.Label(card, text="✓", font=("Courier New", 52, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(28, 0))

        tk.Label(card, text="VOTE SUCCESSFULLY RECORDED",
                 font=("Courier New", 13, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(0, 6))

        tk.Label(card,
                 text=(f"Session {self.session_id} has been sealed.\n"
                       "Your ballot is anonymous and tamper-proof."),
                 font=("Courier New", 9),
                 bg=PURE_WHITE, fg=TEXT_MID, justify="center").pack()

        make_separator(card, color=SLATE_BORDER, pady=12)

        tk.Label(card, text="Thank you for participating in the democratic process.",
                 font=("Courier New", 9, "italic"),
                 bg=PURE_WHITE, fg=TEXT_MID).pack()

        ttk.Button(card, text="RETURN TO MAIN TERMINAL",
                   style="Action.TButton",
                   command=self._full_logout).pack(pady=(18, 0))

    # ══════════════════════════════════════════
    #  SCREEN 4 — ADMIN PANEL
    # ══════════════════════════════════════════
    def show_admin_screen(self):
        self._clear_body()

        # Header row
        hdr = tk.Frame(self.body, bg=SHADOW_GREEN)
        hdr.pack(fill="x")
        tk.Label(hdr, text="  ◆  ADMINISTRATOR CONTROL PANEL  ◆",
                 font=("Courier New", 11, "bold"),
                 bg=SHADOW_GREEN, fg=GOLD_ACCENT).pack(side="left", pady=10, padx=10)
        ttk.Button(hdr, text="[ LOGOUT ]",
                   style="Danger.TButton",
                   command=self._full_logout).pack(side="right", padx=12, pady=8)

        content = tk.Frame(self.body, bg=MINT_TINT)
        content.pack(fill="both", expand=True, padx=24, pady=12)

        # Left: Ballot Results
        left = tk.Frame(content, bg=PURE_WHITE,
                        highlightbackground=SLATE_BORDER, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left, text="LIVE BALLOT RESULTS",
                 font=("Courier New", 11, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(16, 4))

        ballot = load_ballot()
        total = ballot["total_cast_ballots"] or 1

        for candidate, votes in ballot["candidates"].items():
            pct = (votes / total) * 100
            row = tk.Frame(left, bg=PURE_WHITE)
            row.pack(fill="x", padx=16, pady=4)

            tk.Label(row, text=candidate,
                     font=("Courier New", 9, "bold"),
                     bg=PURE_WHITE, fg=TEXT_DARK, anchor="w").pack(fill="x")

            bar_frame = tk.Frame(row, bg=SLATE_BORDER, height=14)
            bar_frame.pack(fill="x")
            bar_frame.pack_propagate(False)

            fill_w = max(int(pct / 100 * 380), 4)
            tk.Frame(bar_frame, bg=DEEP_GREEN, width=fill_w, height=14).pack(side="left")

            tk.Label(row, text=f"{votes} votes  ({pct:.1f}%)",
                     font=("Courier New", 8), bg=PURE_WHITE, fg=TEXT_MID,
                     anchor="e").pack(fill="x")

        make_separator(left, pady=6)
        tk.Label(left, text=f"Total Ballots Cast: {ballot['total_cast_ballots']}",
                 font=("Courier New", 9, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(0, 12))

        # Right: Admin Actions
        right = tk.Frame(content, bg=PURE_WHITE,
                         highlightbackground=SLATE_BORDER, highlightthickness=1,
                         width=210)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        tk.Label(right, text="ADMIN ACTIONS",
                 font=("Courier New", 11, "bold"),
                 bg=PURE_WHITE, fg=DEEP_GREEN).pack(pady=(16, 12))

        def refresh_results():
            self.show_admin_screen()

        def reset_all_votes():
            if messagebox.askyesno("Confirm Reset",
                                   "Reset ALL votes and voter status?\nThis cannot be undone.",
                                   parent=self.root):
                # Reset ballot
                ballot_reset = {"candidates": {k: 0 for k in DEFAULT_BALLOT["candidates"]},
                                "total_cast_ballots": 0}
                save_ballot(ballot_reset)
                # Reset voters
                voters = load_voters()
                for vid in voters:
                    voters[vid]["has_voted"] = False
                save_voters(voters)
                write_audit("FULL SYSTEM RESET by Administrator")
                messagebox.showinfo("Reset Complete", "All votes and voter records have been reset.", parent=self.root)
                self.show_admin_screen()

        def view_registered_voters():
            voters = load_voters()
            win = tk.Toplevel(self.root)
            win.title("Registered Voters")
            win.geometry("500x360")
            win.configure(bg=MINT_TINT)

            tk.Label(win, text="REGISTERED VOTER DATABASE",
                     font=("Courier New", 11, "bold"),
                     bg=MINT_TINT, fg=DEEP_GREEN).pack(pady=(14, 6))

            txt = tk.Text(win, font=("Courier New", 9),
                          bg=PURE_WHITE, fg=TEXT_DARK,
                          relief="solid", bd=1, padx=8, pady=8)
            txt.pack(fill="both", expand=True, padx=20, pady=(0, 16))

            header = f"{'ID':<25} {'Name':<22} {'Voted'}\n{'─'*60}\n"
            txt.insert("end", header)
            for vid, data in voters.items():
                status = "✓ YES" if data["has_voted"] else "○ No"
                txt.insert("end", f"{vid:<25} {data['full_name']:<22} {status}\n")
            txt.config(state="disabled")

        actions = [
            ("↻  REFRESH RESULTS",     "Action.TButton",  refresh_results),
            ("⟳  RESET ALL VOTES",     "Danger.TButton",  reset_all_votes),
            ("👁  VIEW VOTER DATABASE", "Action.TButton",  view_registered_voters),
        ]

        for label, style_name, cmd in actions:
            ttk.Button(right, text=label, style=style_name,
                       command=cmd).pack(fill="x", padx=16, pady=5)

    # ──────────────────────────────────────────
    #  LOGOUT HELPERS
    # ──────────────────────────────────────────
    def _logout(self):
        write_audit(f"SESSION LOGOUT | {self.session_id}")
        self._full_logout()

    def _full_logout(self):
        self.current_voter_id   = None
        self.current_voter_name = None
        self.session_id         = None
        self.selected_candidate.set("")
        self.show_verification_screen()


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    app  = OnlineVotingApp(root)
    root.mainloop()
