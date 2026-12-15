import re
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import psycopg

host = "aws-0-eu-west-1.pooler.supabase.com"
port = 5432
name = "postgres"
user = "postgres.wygwoedvydmkeulkxgjc"
password = "goPk0q1TdcHrqIra"

MAX_SQUAD_SIZE = 24
TIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")

# Sleek Dark Theme Palette
BG_APP = "#0b0d13"
BG_PANEL = "#141824"
BG_ELEVATED = "#1c2233"
BG_INPUT = "#10141f"
BG_ROW_ALT = "#171c2b"
BG_SELECTED = "#1d4ed8"
FG_PRIMARY = "#f8fafc"
FG_SECONDARY = "#94a3b8"
FG_MUTED = "#64748b"
ACCENT_CYAN = "#22d3ee"
ACCENT_BLUE = "#3b82f6"
ACCENT_BLUE_HOVER = "#2563eb"
SUCCESS = "#10b981"
WARNING = "#f59e0b"
DANGER = "#ef4444"
BORDER = "#262e42"

SORT_MODES = [
    ("points_desc", "Order: Points (High → Low)", "score DESC, joined_at ASC, id ASC"),
    ("points_asc", "Order: Points (Low → High)", "score ASC, joined_at ASC, id ASC"),
    ("joined_asc", "Order: Join Date (Oldest → Newest)", "joined_at ASC, score DESC, id ASC"),
    ("joined_desc", "Order: Join Date (Newest → Oldest)", "joined_at DESC, score DESC, id ASC"),
]


def get_conn():
    """Open a TLS-encrypted connection to the Supabase PostgreSQL database."""
    return psycopg.connect(
        host=host,
        port=port,
        dbname=name,
        user=user,
        password=password,
        sslmode="require",
    )


def init_db():
    """Create the players table if it doesn't exist yet."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS players (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(50) NOT NULL,
                    score INTEGER NOT NULL CHECK (score >= 0),
                    joined_at VARCHAR(16) NOT NULL
                )
                """
            )
        conn.commit()


def validate_player_input(player_name: str, score_raw: str, joined_at: str):
    """Validate inputs and return (True, (clean_name, score_int, clean_time)) or (False, error_msg)."""
    clean_name = player_name.strip()
    clean_time = joined_at.strip()

    if not clean_name:
        return False, "Player name cannot be empty."

    if len(clean_name) > 50:
        return False, "Player name must be 50 characters or fewer."

    try:
        score_val = int(score_raw.strip())
    except ValueError:
        return False, "Score must be a valid whole number (e.g., 150)."

    if score_val < 0:
        return False, "Score cannot be negative."

    if not TIME_PATTERN.match(clean_time):
        return False, "Joined time must match YYYY-MM-DD HH:MM (e.g., 2026-12-15 16:00)."

    try:
        datetime.strptime(clean_time, "%Y-%m-%d %H:%M")
    except ValueError:
        return False, "Joined time has an invalid calendar date or clock time."

    return True, (clean_name, score_val, clean_time)


def insert_player(player_name: str, score: int, joined_at: str):
    """Insert a verified player record into PostgreSQL."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO players (name, score, joined_at) VALUES (%s, %s, %s)",
                (player_name, score, joined_at),
            )
        conn.commit()


def update_player(player_id: int, player_name: str, score: int, joined_at: str):
    """Update an existing player record by ID."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE players SET name = %s, score = %s, joined_at = %s WHERE id = %s",
                (player_name, score, joined_at, player_id),
            )
        conn.commit()


def delete_player(player_id: int):
    """Delete a player record by ID."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM players WHERE id = %s", (player_id,))
        conn.commit()


def fetch_players(search_query: str = "", order_clause: str = "score DESC, joined_at ASC, id ASC"):
    """Retrieve players optionally filtered by name or join timestamp and sorted."""
    query = search_query.strip()
    with get_conn() as conn:
        with conn.cursor() as cur:
            if query:
                like_pattern = f"%{query}%"
                cur.execute(
                    f"""
                    SELECT id, name, score, joined_at
                    FROM players
                    WHERE name ILIKE %s OR joined_at ILIKE %s
                    ORDER BY {order_clause}
                    """,
                    (like_pattern, like_pattern),
                )
            else:
                cur.execute(
                    f"SELECT id, name, score, joined_at FROM players ORDER BY {order_clause}"
                )
            return cur.fetchall()


def apply_theme(root: tk.Tk):
    """Configure a polished dark theme across ttk widgets."""
    root.configure(bg=BG_APP)
    style = ttk.Style(root)
    style.theme_use("clam")

    f_base = ("Segoe UI", 10)
    f_bold = ("Segoe UI", 10, "bold")
    f_title = ("Segoe UI", 16, "bold")
    f_sub = ("Segoe UI", 9)

    style.configure("App.TFrame", background=BG_APP)
    style.configure("Panel.TFrame", background=BG_PANEL)
    style.configure("Elevated.TFrame", background=BG_ELEVATED)

    style.configure("Title.TLabel", background=BG_APP, foreground=FG_PRIMARY, font=f_title)
    style.configure("Subtitle.TLabel", background=BG_APP, foreground=FG_SECONDARY, font=f_sub)
    style.configure("PanelLabel.TLabel", background=BG_PANEL, foreground=FG_PRIMARY, font=f_base)
    style.configure("MutedPanel.TLabel", background=BG_PANEL, foreground=FG_SECONDARY, font=f_sub)
    style.configure("Online.TLabel", background=BG_ELEVATED, foreground=SUCCESS, font=("Segoe UI", 9, "bold"))

    style.configure(
        "Card.TLabelframe",
        background=BG_PANEL,
        foreground=ACCENT_CYAN,
        bordercolor=BORDER,
        relief="solid",
        borderwidth=1,
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=BG_PANEL,
        foreground=ACCENT_CYAN,
        font=f_bold,
    )

    style.configure(
        "TEntry",
        fieldbackground=BG_INPUT,
        foreground=FG_PRIMARY,
        insertcolor=ACCENT_CYAN,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=(8, 6),
        font=f_base,
    )
    style.map("TEntry", bordercolor=[("focus", ACCENT_CYAN)])

    style.configure(
        "TButton",
        background=BG_ELEVATED,
        foreground=FG_PRIMARY,
        bordercolor=BORDER,
        lightcolor=BG_ELEVATED,
        darkcolor=BG_ELEVATED,
        padding=(10, 6),
        font=f_base,
    )
    style.map(
        "TButton",
        background=[("active", "#263047"), ("pressed", BORDER)],
        foreground=[("active", FG_PRIMARY)],
    )

    style.configure(
        "Primary.TButton",
        background=ACCENT_BLUE,
        foreground="#ffffff",
        bordercolor=ACCENT_BLUE,
        lightcolor=ACCENT_BLUE,
        darkcolor=ACCENT_BLUE,
        padding=(14, 6),
        font=f_bold,
    )
    style.map(
        "Primary.TButton",
        background=[("active", ACCENT_BLUE_HOVER), ("pressed", ACCENT_BLUE_HOVER)],
        foreground=[("active", "#ffffff")],
    )

    style.configure(
        "Sort.TButton",
        background="#1a293a",
        foreground=ACCENT_CYAN,
        bordercolor="#264663",
        lightcolor="#1a293a",
        darkcolor="#1a293a",
        padding=(10, 6),
        font=f_bold,
    )
    style.map(
        "Sort.TButton",
        background=[("active", "#22384f"), ("pressed", "#1a293a")],
        foreground=[("active", "#ffffff")],
    )

    style.configure(
        "Croissant.TButton",
        background="#3d2810",
        foreground="#fbbf24",
        bordercolor="#92400e",
        lightcolor="#3d2810",
        darkcolor="#3d2810",
        padding=(11, 6),
        font=f_bold,
    )
    style.map(
        "Croissant.TButton",
        background=[("active", "#b45309"), ("pressed", "#92400e")],
        foreground=[("active", "#ffffff")],
    )

    style.configure(
        "Danger.TButton",
        background="#36151c",
        foreground="#fca5a5",
        bordercolor="#7f1d1d",
        lightcolor="#36151c",
        darkcolor="#36151c",
        padding=(10, 6),
        font=f_base,
    )
    style.map(
        "Danger.TButton",
        background=[("active", DANGER), ("pressed", DANGER)],
        foreground=[("active", "#ffffff")],
    )

    style.configure(
        "Treeview",
        background=BG_INPUT,
        foreground=FG_PRIMARY,
        fieldbackground=BG_INPUT,
        bordercolor=BORDER,
        rowheight=32,
        font=f_base,
    )
    style.configure(
        "Treeview.Heading",
        background=BG_ELEVATED,
        foreground=ACCENT_CYAN,
        bordercolor=BORDER,
        relief="flat",
        padding=(8, 7),
        font=f_bold,
    )
    style.map("Treeview.Heading", background=[("active", "#263047")])
    style.map(
        "Treeview",
        background=[("selected", BG_SELECTED)],
        foreground=[("selected", "#ffffff")],
    )

    style.configure(
        "Vertical.TScrollbar",
        background=BG_ELEVATED,
        troughcolor=BG_INPUT,
        bordercolor=BORDER,
        arrowcolor=FG_SECONDARY,
    )


class StatCard(tk.Frame):
    """Compact metric card for the top stats strip."""

    def __init__(self, parent, title: str, initial_value: str, value_color: str = FG_PRIMARY):
        super().__init__(
            parent,
            bg=BG_PANEL,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        tk.Label(
            self,
            text=title.upper(),
            bg=BG_PANEL,
            fg=FG_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor=tk.W)

        self.value_label = tk.Label(
            self,
            text=initial_value,
            bg=BG_PANEL,
            fg=value_color,
            font=("Segoe UI", 14, "bold"),
        )
        self.value_label.pack(anchor=tk.W, pady=(2, 0))

    def set_value(self, text: str, color: str | None = None):
        opts = {"text": text}
        if color:
            opts["fg"] = color
        self.value_label.configure(**opts)


class EditPlayerDialog(tk.Toplevel):
    """Modal dark dialog for editing a selected player."""

    def __init__(self, parent: tk.Tk, player_row: tuple, on_saved):
        super().__init__(parent)
        self.title(f"Edit Player #{player_row[0]}")
        self.geometry("420x235")
        self.resizable(False, False)
        self.configure(bg=BG_APP)
        self.transient(parent)
        self.grab_set()

        self.player_id = player_row[0]
        self.on_saved = on_saved

        card = ttk.Frame(self, style="Panel.TFrame", padding=18)
        card.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        ttk.Label(card, text="Player Name", style="PanelLabel.TLabel").grid(row=0, column=0, sticky=tk.W, pady=6)
        self.name_var = tk.StringVar(value=player_row[1])
        name_entry = ttk.Entry(card, textvariable=self.name_var, width=28)
        name_entry.grid(row=0, column=1, pady=6, padx=(10, 0))
        name_entry.focus_set()

        ttk.Label(card, text="Score", style="PanelLabel.TLabel").grid(row=1, column=0, sticky=tk.W, pady=6)
        self.score_var = tk.StringVar(value=str(player_row[2]))
        ttk.Entry(card, textvariable=self.score_var, width=28).grid(row=1, column=1, pady=6, padx=(10, 0))

        ttk.Label(card, text="Joined Time", style="PanelLabel.TLabel").grid(row=2, column=0, sticky=tk.W, pady=6)
        self.time_var = tk.StringVar(value=player_row[3])
        ttk.Entry(card, textvariable=self.time_var, width=28).grid(row=2, column=1, pady=6, padx=(10, 0))

        btn_row = ttk.Frame(card, style="Panel.TFrame")
        btn_row.grid(row=3, column=0, columnspan=2, sticky=tk.E, pady=(16, 0))

        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=(8, 0))
        ttk.Button(btn_row, text="Save Changes", style="Primary.TButton", command=self._save).pack(side=tk.RIGHT)

        self.bind("<Return>", lambda _e: self._save())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _save(self):
        is_valid, result = validate_player_input(
            self.name_var.get(),
            self.score_var.get(),
            self.time_var.get(),
        )
        if not is_valid:
            messagebox.showwarning("Invalid Input", result, parent=self)
            return

        clean_name, score_val, clean_time = result
        try:
            update_player(self.player_id, clean_name, score_val, clean_time)
        except psycopg.Error as exc:
            messagebox.showerror("Database Error", f"Could not update player:\n{exc}", parent=self)
            return

        self.on_saved(clean_name, score_val)
        self.destroy()


class PlayerTrackerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Squad Score & Join Tracker")
        self.root.geometry("980x670")
        self.root.minsize(840, 560)
        self.sort_index = 0
        self.current_rows = []

        apply_theme(self.root)
        self._build_ui()
        self.refresh_player_list()

    def _build_ui(self):
        container = ttk.Frame(self.root, style="App.TFrame", padding=16)
        container.pack(fill=tk.BOTH, expand=True)

        # --- Top Header ---
        top_bar = ttk.Frame(container, style="App.TFrame")
        top_bar.pack(fill=tk.X, pady=(0, 12))

        title_box = ttk.Frame(top_bar, style="App.TFrame")
        title_box.pack(side=tk.LEFT)
        ttk.Label(title_box, text="Squad Score & Join Tracker", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            title_box,
            text="24-Friend Live Leaderboard • Supabase PostgreSQL",
            style="Subtitle.TLabel",
        ).pack(anchor=tk.W)

        pill = ttk.Frame(top_bar, style="Elevated.TFrame", padding=(12, 6))
        pill.pack(side=tk.RIGHT)
        ttk.Label(pill, text="● CONNECTED", style="Online.TLabel").pack()

        # --- Stats Row ---
        stats_row = ttk.Frame(container, style="App.TFrame")
        stats_row.pack(fill=tk.X, pady=(0, 12))
        stats_row.columnconfigure((0, 1, 2), weight=1, uniform="stats")

        self.stat_roster = StatCard(stats_row, "Squad Roster", f"0 / {MAX_SQUAD_SIZE}", ACCENT_CYAN)
        self.stat_roster.grid(row=0, column=0, sticky=tk.EW, padx=(0, 8))

        self.stat_top = StatCard(stats_row, "Top Score", "—", WARNING)
        self.stat_top.grid(row=0, column=1, sticky=tk.EW, padx=4)

        self.stat_avg = StatCard(stats_row, "Average Score", "0", SUCCESS)
        self.stat_avg.grid(row=0, column=2, sticky=tk.EW, padx=(8, 0))

        # --- Add Player Card ---
        add_card = ttk.LabelFrame(container, text="  Add Player  ", style="Card.TLabelframe", padding=14)
        add_card.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(add_card, text="Player Name", style="PanelLabel.TLabel").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.name_entry = ttk.Entry(add_card, width=26)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, padx=(8, 22), pady=4)
        self.name_entry.bind("<Return>", lambda _e: self.handle_add_player())

        ttk.Label(add_card, text="Score", style="PanelLabel.TLabel").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.score_entry = ttk.Entry(add_card, width=16)
        self.score_entry.grid(row=0, column=3, sticky=tk.W, padx=(8, 0), pady=4)
        self.score_entry.bind("<Return>", lambda _e: self.handle_add_player())

        ttk.Label(add_card, text="Joined Time", style="PanelLabel.TLabel").grid(row=1, column=0, sticky=tk.W, pady=6)
        self.time_entry = ttk.Entry(add_card, width=26)
        self.time_entry.grid(row=1, column=1, sticky=tk.W, padx=(8, 8), pady=6)
        self.time_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.time_entry.bind("<Return>", lambda _e: self.handle_add_player())

        ttk.Button(add_card, text="Use Now", command=self.fill_current_time).grid(
            row=1, column=2, sticky=tk.W, padx=(8, 0), pady=6
        )

        ttk.Button(
            add_card,
            text="+ Save Player",
            style="Primary.TButton",
            command=self.handle_add_player,
        ).grid(row=1, column=3, sticky=tk.E, pady=6)

        self.status_label = tk.Label(
            add_card,
            text="Tip: Click 'Order' or column headers to sort by Points or Join Date before kicking.",
            bg=BG_PANEL,
            fg=FG_SECONDARY,
            font=("Segoe UI", 9),
        )
        self.status_label.grid(row=2, column=0, columnspan=4, sticky=tk.W, pady=(6, 0))

        # --- Leaderboard & Controls Card ---
        board_card = ttk.LabelFrame(container, text="  Leaderboard & Kick Check  ", style="Card.TLabelframe", padding=14)
        board_card.pack(fill=tk.BOTH, expand=True)

        toolbar_top = ttk.Frame(board_card, style="Panel.TFrame")
        toolbar_top.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(toolbar_top, text="Search", style="PanelLabel.TLabel").pack(side=tk.LEFT, padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh_player_list())
        ttk.Entry(toolbar_top, textvariable=self.search_var, width=20).pack(side=tk.LEFT, padx=(0, 6))

        ttk.Button(toolbar_top, text="Clear", command=self.clear_search).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(toolbar_top, text="Refresh", command=self.refresh_player_list).pack(side=tk.LEFT, padx=(0, 10))

        self.sort_btn = ttk.Button(
            toolbar_top,
            text=SORT_MODES[0][1],
            style="Sort.TButton",
            command=self.cycle_sort_mode,
        )
        self.sort_btn.pack(side=tk.LEFT)

        self.count_label = ttk.Label(toolbar_top, text="Showing 0 players", style="MutedPanel.TLabel")
        self.count_label.pack(side=tk.RIGHT)

        toolbar_actions = ttk.Frame(board_card, style="Panel.TFrame")
        toolbar_actions.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(toolbar_actions, text="+10 Pts", command=lambda: self.adjust_selected_score(10)).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(toolbar_actions, text="-10 Pts", command=lambda: self.adjust_selected_score(-10)).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(toolbar_actions, text="Edit", command=self.handle_edit_player).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(toolbar_actions, text="Delete", style="Danger.TButton", command=self.handle_delete_player).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Button(
            toolbar_actions,
            text="🥐 Croissant (Kick Check)",
            style="Croissant.TButton",
            command=self.handle_croissant_kick,
        ).pack(side=tk.RIGHT)

        table_frame = ttk.Frame(board_card, style="Panel.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("rank", "id", "name", "score", "joined_at")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        self.tree.heading("rank", text="Rank")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Player Name")
        self.tree.heading("score", text="Score ⇅", command=lambda: self.set_sort_family("points"))
        self.tree.heading("joined_at", text="Joined At ⇅", command=lambda: self.set_sort_family("joined"))

        self.tree.column("rank", width=85, anchor=tk.CENTER)
        self.tree.column("id", width=60, anchor=tk.CENTER)
        self.tree.column("name", width=290, anchor=tk.W)
        self.tree.column("score", width=130, anchor=tk.E)
        self.tree.column("joined_at", width=200, anchor=tk.CENTER)

        self.tree.tag_configure("odd", background=BG_INPUT)
        self.tree.tag_configure("even", background=BG_ROW_ALT)
        self.tree.tag_configure("gold", foreground="#facc15")
        self.tree.tag_configure("silver", foreground="#e2e8f0")
        self.tree.tag_configure("bronze", foreground="#fb923c")
        self.tree.tag_configure("kick_risk", foreground="#f87171")

        self.tree.bind("<Double-1>", lambda _e: self.handle_edit_player())
        self.tree.bind("<Delete>", lambda _e: self.handle_delete_player())

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _set_status(self, msg: str, color: str = FG_SECONDARY):
        self.status_label.configure(text=msg, fg=color)

    def cycle_sort_mode(self):
        self.sort_index = (self.sort_index + 1) % len(SORT_MODES)
        _, label, _ = SORT_MODES[self.sort_index]
        self.sort_btn.configure(text=label)
        self.refresh_player_list()

    def set_sort_family(self, family: str):
        current_key = SORT_MODES[self.sort_index][0]
        if family == "points":
            self.sort_index = 1 if current_key == "points_desc" else 0
        else:
            self.sort_index = 3 if current_key == "joined_asc" else 2
        self.sort_btn.configure(text=SORT_MODES[self.sort_index][1])
        self.refresh_player_list()

    def fill_current_time(self):
        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))

    def clear_search(self):
        self.search_var.set("")

    def _get_selected_player(self, silent: bool = False):
        selection = self.tree.selection()
        if not selection:
            if not silent:
                messagebox.showinfo("No Selection", "Select a player row in the leaderboard first.")
            return None
        values = self.tree.item(selection[0], "values")
        # values: (rank, id, name, score, joined_at)
        return int(values[1]), str(values[2]), int(values[3]), str(values[4])

    def _update_stats(self, rows: list):
        total = len(rows)
        self.stat_roster.set_value(f"{total} / {MAX_SQUAD_SIZE}", WARNING if total >= MAX_SQUAD_SIZE else ACCENT_CYAN)

        if not rows:
            self.stat_top.set_value("—", FG_SECONDARY)
            self.stat_avg.set_value("0", FG_SECONDARY)
            return

        scores = [int(r[2]) for r in rows]
        top_score = max(scores)
        avg_score = round(sum(scores) / len(scores), 1)

        self.stat_top.set_value(f"{top_score} pts", WARNING)
        self.stat_avg.set_value(f"{avg_score} pts", SUCCESS)

    def handle_add_player(self):
        is_valid, result = validate_player_input(
            self.name_entry.get(),
            self.score_entry.get(),
            self.time_entry.get(),
        )
        if not is_valid:
            self._set_status(f"Error: {result}", DANGER)
            messagebox.showwarning("Invalid Input", result)
            return

        clean_name, score_val, clean_time = result
        try:
            insert_player(clean_name, score_val, clean_time)
        except psycopg.Error as exc:
            self._set_status("Could not save player to database.", DANGER)
            messagebox.showerror("Database Error", f"Failed to save player:\n{exc}")
            return

        self.name_entry.delete(0, tk.END)
        self.score_entry.delete(0, tk.END)
        self.fill_current_time()
        self.name_entry.focus_set()

        self._set_status(f"Saved '{clean_name}' ({score_val} pts) to Supabase.", SUCCESS)
        self.refresh_player_list()

    def adjust_selected_score(self, delta: int):
        row = self._get_selected_player()
        if row is None:
            return

        player_id, player_name, current_score, joined_at = row
        new_score = max(0, current_score + delta)

        try:
            update_player(player_id, player_name, new_score, joined_at)
        except psycopg.Error as exc:
            self._set_status("Could not update score.", DANGER)
            messagebox.showerror("Database Error", f"Failed to update score:\n{exc}")
            return

        self._set_status(f"{player_name}: {current_score} -> {new_score} pts.", SUCCESS)
        self.refresh_player_list()

    def handle_edit_player(self):
        row = self._get_selected_player()
        if row is None:
            return

        def on_saved(updated_name: str, updated_score: int):
            self._set_status(f"Updated '{updated_name}' ({updated_score} pts).", SUCCESS)
            self.refresh_player_list()

        EditPlayerDialog(self.root, row, on_saved)

    def handle_delete_player(self):
        row = self._get_selected_player()
        if row is None:
            return

        player_id, player_name, _, _ = row
        if not messagebox.askyesno("Confirm Delete", f"Delete '{player_name}' (#{player_id})?"):
            return

        try:
            delete_player(player_id)
        except psycopg.Error as exc:
            self._set_status("Could not delete player.", DANGER)
            messagebox.showerror("Database Error", f"Failed to delete player:\n{exc}")
            return

        self._set_status(f"Deleted '{player_name}' from Supabase.", SUCCESS)
        self.refresh_player_list()

    def handle_croissant_kick(self):
        """Check who is at the bottom by Points + Join Date and optionally kick them."""
        if not self.current_rows:
            messagebox.showinfo("Croissant Kick Check", "No players in the list to check.")
            return

        # Kick candidate: lowest score first; if tied on points, newest join_at goes first
        kick_candidate = min(
            self.current_rows,
            key=lambda r: (int(r[2]), -int(datetime.strptime(r[3], "%Y-%m-%d %H:%M").timestamp())),
        )
        selected = self._get_selected_player(silent=True)
        target = selected if selected is not None else kick_candidate

        target_id, target_name, target_score, target_joined = target
        cand_id, cand_name, cand_score, cand_joined = kick_candidate

        summary = (
            f"Lowest by Points & Join Date:\n"
            f"• {cand_name} (#{cand_id}) — {cand_score} pts | Joined {cand_joined}\n\n"
        )
        if selected is not None and target_id != cand_id:
            summary += (
                f"Currently Selected:\n"
                f"• {target_name} (#{target_id}) — {target_score} pts | Joined {target_joined}\n\n"
            )

        summary += f"🥐 Kick '{target_name}' ({target_score} pts, joined {target_joined}) from the squad?"

        if not messagebox.askyesno("🥐 Croissant Kick Check", summary):
            self._set_status(
                f"Kick candidate: {cand_name} ({cand_score} pts, joined {cand_joined}).",
                WARNING,
            )
            return

        try:
            delete_player(target_id)
        except psycopg.Error as exc:
            self._set_status("Could not kick player.", DANGER)
            messagebox.showerror("Database Error", f"Failed to kick player:\n{exc}")
            return

        self._set_status(f"🥐 Kicked '{target_name}' ({target_score} pts) from the squad.", WARNING)
        self.refresh_player_list()

    def refresh_player_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        order_clause = SORT_MODES[self.sort_index][2]
        try:
            rows = fetch_players(self.search_var.get(), order_clause)
        except psycopg.Error as exc:
            self._set_status("Database connection error.", DANGER)
            messagebox.showerror("Database Error", f"Could not load players:\n{exc}")
            return

        self.current_rows = rows

        lowest_id = None
        if rows:
            lowest_row = min(
                rows,
                key=lambda r: (int(r[2]), -int(datetime.strptime(r[3], "%Y-%m-%d %H:%M").timestamp())),
            )
            lowest_id = lowest_row[0]

        sort_key = SORT_MODES[self.sort_index][0]
        for idx, row in enumerate(rows, start=1):
            player_id, player_name, player_score, joined_at = row
            if sort_key == "points_desc":
                rank_text = {1: "1st", 2: "2nd", 3: "3rd"}.get(idx, f"#{idx}")
            else:
                rank_text = f"#{idx}"

            tags = ["even" if idx % 2 == 0 else "odd"]
            if player_id == lowest_id and len(rows) > 1:
                tags.append("kick_risk")
            elif sort_key == "points_desc":
                if idx == 1:
                    tags.append("gold")
                elif idx == 2:
                    tags.append("silver")
                elif idx == 3:
                    tags.append("bronze")

            self.tree.insert(
                "",
                tk.END,
                values=(rank_text, player_id, player_name, player_score, joined_at),
                tags=tuple(tags),
            )

        self._update_stats(rows)
        self.count_label.configure(text=f"Showing {len(rows)} player(s)")


if __name__ == "__main__":
    try:
        init_db()
    except psycopg.Error as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Connection Failed",
            f"Could not connect to Supabase PostgreSQL.\nCheck host / port / user:\n\n{exc}",
        )
        raise SystemExit(1)

    root = tk.Tk()
    app = PlayerTrackerApp(root)
    root.mainloop()