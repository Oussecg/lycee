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

TIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")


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
        return False, "Score must be a valid integer (e.g., 150)."

    if score_val < 0:
        return False, "Score cannot be negative."

    if not TIME_PATTERN.match(clean_time):
        return False, "Joined time must follow YYYY-MM-DD HH:MM (e.g., 2026-12-15 14:30)."

    try:
        datetime.strptime(clean_time, "%Y-%m-%d %H:%M")
    except ValueError:
        return False, "Joined time contains an invalid date or clock time."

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


def fetch_players(search_query: str = ""):
    """Retrieve players optionally filtered by name or join timestamp."""
    query = search_query.strip()
    with get_conn() as conn:
        with conn.cursor() as cur:
            if query:
                like_pattern = f"%{query}%"
                cur.execute(
                    """
                    SELECT id, name, score, joined_at
                    FROM players
                    WHERE name ILIKE %s OR joined_at ILIKE %s
                    ORDER BY score DESC, id ASC
                    """,
                    (like_pattern, like_pattern),
                )
            else:
                cur.execute(
                    "SELECT id, name, score, joined_at FROM players ORDER BY score DESC, id ASC"
                )
            return cur.fetchall()


class EditPlayerDialog(tk.Toplevel):
    """Modal dialog for editing a selected player row."""

    def __init__(self, parent: tk.Tk, player_row: tuple, on_saved):
        super().__init__(parent)
        self.title(f"Edit Player #{player_row[0]}")
        self.geometry("360x190")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.player_id = player_row[0]
        self.on_saved = on_saved

        frame = ttk.Frame(self, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Player Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar(value=player_row[1])
        ttk.Entry(frame, textvariable=self.name_var, width=28).grid(row=0, column=1, pady=5, padx=(8, 0))

        ttk.Label(frame, text="Score:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.score_var = tk.StringVar(value=str(player_row[2]))
        ttk.Entry(frame, textvariable=self.score_var, width=28).grid(row=1, column=1, pady=5, padx=(8, 0))

        ttk.Label(frame, text="Joined Time:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.time_var = tk.StringVar(value=player_row[3])
        ttk.Entry(frame, textvariable=self.time_var, width=28).grid(row=2, column=1, pady=5, padx=(8, 0))

        btn_row = ttk.Frame(frame)
        btn_row.grid(row=3, column=0, columnspan=2, sticky=tk.E, pady=(14, 0))

        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(btn_row, text="Save Changes", command=self._save).pack(side=tk.RIGHT)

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
        update_player(self.player_id, clean_name, score_val, clean_time)
        self.on_saved(clean_name, score_val)
        self.destroy()


class PlayerTrackerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Player Score & Join Tracker (Online)")
        self.root.geometry("760x500")
        self.root.minsize(660, 420)

        self._build_ui()
        self.refresh_player_list()

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=14)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Option 1: Input & Save Section ---
        input_group = ttk.LabelFrame(main_frame, text="Option 1: Add Player (Validated)", padding=12)
        input_group.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(input_group, text="Player Name:").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.name_entry = ttk.Entry(input_group, width=28)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, padx=(6, 18), pady=4)

        ttk.Label(input_group, text="Score:").grid(row=0, column=2, sticky=tk.W, pady=4)
        self.score_entry = ttk.Entry(input_group, width=16)
        self.score_entry.grid(row=0, column=3, sticky=tk.W, padx=(6, 0), pady=4)

        ttk.Label(input_group, text="Joined Time:").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.time_entry = ttk.Entry(input_group, width=28)
        self.time_entry.grid(row=1, column=1, sticky=tk.W, padx=(6, 8), pady=4)
        self.time_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))

        now_btn = ttk.Button(input_group, text="Use Current Time", command=self.fill_current_time)
        now_btn.grid(row=1, column=2, sticky=tk.W, pady=4)

        add_btn = ttk.Button(input_group, text="Validate & Save to DB", command=self.handle_add_player)
        add_btn.grid(row=1, column=3, sticky=tk.E, pady=4)

        self.status_label = ttk.Label(input_group, text="", foreground="#1b5e20")
        self.status_label.grid(row=2, column=0, columnspan=4, sticky=tk.W, pady=(6, 0))

        # --- Option 2: Search, Refresh, Edit, Delete & Display Section ---
        list_group = ttk.LabelFrame(main_frame, text="Option 2: Online Database Player List & Controls", padding=12)
        list_group.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(list_group)
        toolbar.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(0, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh_player_list())
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=22)
        search_entry.pack(side=tk.LEFT, padx=(0, 4))

        clear_btn = ttk.Button(toolbar, text="Clear", command=self.clear_search)
        clear_btn.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(toolbar, text="Refresh List", command=self.refresh_player_list).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(toolbar, text="Edit Selected", command=self.handle_edit_player).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(toolbar, text="Delete Selected", command=self.handle_delete_player).pack(side=tk.LEFT)

        self.count_label = ttk.Label(toolbar, text="Showing 0 players")
        self.count_label.pack(side=tk.RIGHT)

        columns = ("id", "name", "score", "joined_at")
        self.tree = ttk.Treeview(list_group, columns=columns, show="headings", height=10)
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Player Name")
        self.tree.heading("score", text="Score")
        self.tree.heading("joined_at", text="Time Joined")

        self.tree.column("id", width=55, anchor=tk.CENTER)
        self.tree.column("name", width=240, anchor=tk.W)
        self.tree.column("score", width=110, anchor=tk.E)
        self.tree.column("joined_at", width=190, anchor=tk.CENTER)

        self.tree.bind("<Double-1>", lambda _e: self.handle_edit_player())

        scrollbar = ttk.Scrollbar(list_group, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def fill_current_time(self):
        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))

    def clear_search(self):
        self.search_var.set("")

    def _get_selected_player(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("No Selection", "Please select a player row in the table first.")
            return None
        values = self.tree.item(selection[0], "values")
        return int(values[0]), str(values[1]), int(values[2]), str(values[3])

    def handle_add_player(self):
        is_valid, result = validate_player_input(
            self.name_entry.get(),
            self.score_entry.get(),
            self.time_entry.get(),
        )
        if not is_valid:
            self.status_label.configure(text=f"Error: {result}", foreground="#b71c1c")
            messagebox.showwarning("Invalid Input", result)
            return

        clean_name, score_val, clean_time = result
        try:
            insert_player(clean_name, score_val, clean_time)
        except psycopg.Error as exc:
            messagebox.showerror("Database Error", f"Could not save player:\n{exc}")
            return

        self.name_entry.delete(0, tk.END)
        self.score_entry.delete(0, tk.END)
        self.fill_current_time()

        self.status_label.configure(
            text=f"Saved '{clean_name}' (Score: {score_val}) to Supabase.",
            foreground="#1b5e20",
        )
        self.refresh_player_list()

    def handle_edit_player(self):
        row = self._get_selected_player()
        if row is None:
            return

        def on_saved(updated_name: str, updated_score: int):
            self.status_label.configure(
                text=f"Updated '{updated_name}' (Score: {updated_score}).",
                foreground="#1b5e20",
            )
            self.refresh_player_list()

        EditPlayerDialog(self.root, row, on_saved)

    def handle_delete_player(self):
        row = self._get_selected_player()
        if row is None:
            return

        player_id, player_name, _, _ = row
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Delete player '{player_name}' (ID #{player_id}) from the database?",
        )
        if not confirmed:
            return

        try:
            delete_player(player_id)
        except psycopg.Error as exc:
            messagebox.showerror("Database Error", f"Could not delete player:\n{exc}")
            return

        self.status_label.configure(
            text=f"Deleted '{player_name}' from Supabase.",
            foreground="#1b5e20",
        )
        self.refresh_player_list()

    def refresh_player_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            rows = fetch_players(self.search_var.get())
        except psycopg.Error as exc:
            self.status_label.configure(text="Database connection error.", foreground="#b71c1c")
            messagebox.showerror("Database Error", f"Could not load players:\n{exc}")
            return

        for row in rows:
            self.tree.insert("", tk.END, values=row)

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