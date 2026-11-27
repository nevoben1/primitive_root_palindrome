"""Tkinter GUI: is g a primitive root mod p (g chosen by the user, default 2), and is the order string a palindrome?

Tabs:
  * Single number - check one p in detail.
  * Range         - check every number in [from, to], then view / save a full report.

Run:  python app.py
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from number_theory import DEFAULT_G, analyze, primes_with_root
from report import (DEFAULT_FILTER, FILTERS, apply_filter, build_report, describe, status,
                    summary, write_csv, yn)

GREEN, RED, GREY = "#1e8e3e", "#d93025", "#80868b"
MAX_TABLE_ROWS = 5000
MAX_P = 10_000_000
MAX_SPAN = 100_000
BATCH_VERIFY_LIMIT = 3000   # brute-force check only for small p in range mode
FORMULA = "Formula: if g is a primitive root mod p, then ord(g^k) = φ(p) / gcd(k, φ(p)),  φ(p) = p − 1."


def parse_int(raw: str, name: str) -> int:
    try:
        return int(raw.strip())
    except ValueError:
        raise ValueError(f"{name}: “{raw}” is not a whole number.")


class SingleTab(ttk.Frame):
    def __init__(self, master, get_g):
        super().__init__(master, padding=12)
        self.get_g = get_g
        self._build()
        self.refresh_g(DEFAULT_G)

    def _build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        ttk.Label(bar, text="Number p:").pack(side="left")
        self.var_p = tk.StringVar(value="13")
        self.entry = ttk.Entry(bar, textvariable=self.var_p, width=14, font=("Consolas", 12))
        self.entry.pack(side="left", padx=6)
        self.entry.bind("<Return>", lambda e: self.run())
        ttk.Button(bar, text="Check", command=self.run).pack(side="left")
        self.var_incl = tk.BooleanVar(value=False)
        ttk.Checkbutton(bar, text="include k = φ(p)", variable=self.var_incl,
                        command=self.run).pack(side="left", padx=12)
        ttk.Button(bar, text="Clear", command=self.clear).pack(side="right")

        self.lbl_sugg = ttk.Label(self, text="", style="Sub.TLabel", wraplength=850)
        self.lbl_sugg.pack(anchor="w", pady=(6, 10))

        cards = ttk.Frame(self)
        cards.pack(fill="x")
        self.card_prime = self._card(cards, "Is p prime?")
        self.card_root = self._card(cards, "Is g a primitive root?")
        self.card_pal = self._card(cards, "Order string palindrome?")

        self.msg = ttk.Label(self, text="", wraplength=850, justify="left")
        self.msg.pack(anchor="w", pady=(10, 4))

        sf = ttk.LabelFrame(self, text="Order string (k ascending)", style="Card.TLabelframe", padding=6)
        sf.pack(fill="x")
        self.txt = tk.Text(sf, height=3, wrap="word", font=("Consolas", 11), relief="flat")
        self.txt.pack(fill="x")
        self.txt.configure(state="disabled")

        tf = ttk.LabelFrame(self, text="Details: k with gcd(k, φ(p)) ≠ 1", style="Card.TLabelframe", padding=6)
        tf.pack(fill="both", expand=True, pady=(8, 0))
        cols = ("k", "gcd", "power", "order", "check")
        heads = ("k", "gcd(k, φ)", "g^k mod p", "ord(g^k) = φ/gcd", "brute-force check")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings")
        for c, h in zip(cols, heads):
            self.tree.heading(c, text=h)
            self.tree.column(c, anchor="center", width=140)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("bad", foreground=RED)

    @staticmethod
    def _card(parent, title):
        f = ttk.LabelFrame(parent, text=title, style="Card.TLabelframe", padding=8)
        f.pack(side="left", fill="x", expand=True, padx=(0, 8))
        lbl = tk.Label(f, text="—", font=("Segoe UI", 14, "bold"), fg=GREY)
        lbl.pack()
        lbl.frame = f
        return lbl

    def refresh_g(self, g):
        """Update labels that mention g."""
        sugg = ", ".join(map(str, primes_with_root(g, 150))) or "none up to 150"
        self.lbl_sugg.configure(text=f"Try primes where {g} is a primitive root: {sugg}")
        self.card_root.frame.configure(text=f"Is {g} a primitive root?")
        self.tree.heading("power", text=f"{g}^k mod p")
        self.tree.heading("order", text=f"ord({g}^k) = φ/gcd")

    @staticmethod
    def _set(card, value):
        if value is None:
            card.configure(text="—", fg=GREY)
        else:
            card.configure(text="YES" if value else "NO", fg=GREEN if value else RED)

    def _set_text(self, s):
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.insert("1.0", s)
        self.txt.configure(state="disabled")

    def clear(self):
        for c in (self.card_prime, self.card_root, self.card_pal):
            self._set(c, None)
        self.msg.configure(text="", foreground="")
        self._set_text("")
        self.tree.delete(*self.tree.get_children())

    def run(self):
        self.clear()
        g = self.get_g()
        if g is None:
            return
        try:
            p = parse_int(self.var_p.get(), "p")
        except ValueError as e:
            self.msg.configure(text=f"{e} Please enter an integer.", foreground=RED)
            return
        if p > MAX_P:
            self.msg.configure(text=f"Please enter p ≤ {MAX_P:,} (larger values make the table huge).",
                               foreground=RED)
            return

        res = analyze(p, g=g, include_phi=self.var_incl.get())
        self._set(self.card_prime, res.prime)

        if not res.prime:
            self.msg.configure(text=f"{p} is not prime — skipped (we only check primes).", foreground=RED)
            return

        self._set(self.card_root, res.is_root)
        if not res.is_root:
            why = (f"{g} ≡ 0 (mod {p}), so it is not invertible." if res.ord_g is None
                   else f"ord({g}) mod {p} = {res.ord_g}, but φ({p}) = {res.phi}.")
            self.msg.configure(text=f"{g} is NOT a primitive root mod {p}. {why}", foreground=RED)
            return

        self._set(self.card_pal, res.sequence_palindrome)
        rng = f"1 ≤ k ≤ {res.phi}" if self.var_incl.get() else f"1 ≤ k < {res.phi}"
        digit = "also" if res.digit_palindrome else "NOT"
        self.msg.configure(
            foreground="",
            text=(f"φ({p}) = {res.phi}. Found {len(res.rows)} values of k in {rng} with gcd(k, φ) ≠ 1.\n"
                  f"Sequence of orders is {'a palindrome' if res.sequence_palindrome else 'NOT a palindrome'}. "
                  f"Raw digit string (no separators) is {digit} a palindrome."
                  + ("" if res.verified else "  (Brute-force check skipped: p > 20000.)")),
        )
        self._set_text(res.order_string if res.rows else "(no k with gcd ≠ 1 in range)")

        for r in res.rows[:MAX_TABLE_ROWS]:
            chk = "—" if r.order_check is None else ("✔" if r.order_check == r.order else f"✘ {r.order_check}")
            tag = ("bad",) if r.order_check not in (None, r.order) else ()
            self.tree.insert("", "end", values=(r.k, r.gcd, r.power, r.order, chk), tags=tag)
        if len(res.rows) > MAX_TABLE_ROWS:
            self.tree.insert("", "end", values=("…", f"{len(res.rows) - MAX_TABLE_ROWS} more", "", "", ""))


class RangeTab(ttk.Frame):
    """Run many checks in a row, then show / save a detailed report."""

    CHUNK = 25  # numbers analysed per UI tick (keeps window responsive)

    def __init__(self, master, get_g):
        super().__init__(master, padding=12)
        self.get_g = get_g
        self.used_g = DEFAULT_G
        self.results = []
        self.by_iid = {}
        self._job = None
        self._build()

    def _build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        ttk.Label(bar, text="From:").pack(side="left")
        self.var_from = tk.StringVar(value="1")
        e1 = ttk.Entry(bar, textvariable=self.var_from, width=10, font=("Consolas", 12))
        e1.pack(side="left", padx=(4, 10))
        ttk.Label(bar, text="To:").pack(side="left")
        self.var_to = tk.StringVar(value="100")
        e2 = ttk.Entry(bar, textvariable=self.var_to, width=10, font=("Consolas", 12))
        e2.pack(side="left", padx=4)
        for e in (e1, e2):
            e.bind("<Return>", lambda ev: self.start())
        self.btn_run = ttk.Button(bar, text="Run", command=self.start)
        self.btn_run.pack(side="left", padx=(10, 4))
        self.btn_stop = ttk.Button(bar, text="Stop", command=self.stop, state="disabled")
        self.btn_stop.pack(side="left")
        self.btn_save = ttk.Button(bar, text="Save report…", command=self.save, state="disabled")
        self.btn_save.pack(side="right")
        self.btn_full = ttk.Button(bar, text="View full report", command=self.view_full, state="disabled")
        self.btn_full.pack(side="right", padx=6)

        opts = ttk.Frame(self)
        opts.pack(fill="x", pady=(8, 0))
        self.var_incl = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="include k = φ(p)", variable=self.var_incl).pack(side="left")
        self.var_verify = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts, text=f"brute-force verify orders (p ≤ {BATCH_VERIFY_LIMIT})",
                        variable=self.var_verify).pack(side="left", padx=12)

        flt = ttk.Frame(self)
        flt.pack(fill="x", pady=(8, 0))
        ttk.Label(flt, text="Show:").pack(side="left")
        self.var_filter = tk.StringVar(value=DEFAULT_FILTER)
        cb = ttk.Combobox(flt, textvariable=self.var_filter, values=list(FILTERS),
                          state="readonly", width=32)
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._refill())
        self.lbl_shown = ttk.Label(flt, text="", style="Sub.TLabel")
        self.lbl_shown.pack(side="left", padx=8)

        prog = ttk.Frame(self)
        prog.pack(fill="x", pady=(8, 0))
        self.progress = ttk.Progressbar(prog, mode="determinate")
        self.progress.pack(side="left", fill="x", expand=True)
        self.lbl_status = ttk.Label(prog, text="Enter a range and press Run.", width=46, anchor="e")
        self.lbl_status.pack(side="right", padx=(8, 0))

        self.lbl_summary = ttk.Label(self, text="", justify="left", wraplength=850)
        self.lbl_summary.pack(anchor="w", pady=(8, 4))

        pane = ttk.PanedWindow(self, orient="vertical")
        pane.pack(fill="both", expand=True)

        tf = ttk.LabelFrame(pane, text="Results (click a row for its detailed report)",
                            style="Card.TLabelframe", padding=6)
        cols = ("p", "prime", "root", "phi", "count", "seq", "digit", "status")
        heads = ("p", "prime?", "g prim. root?", "φ(p)", "# k (gcd≠1)",
                 "sequence palindrome", "digit palindrome", "status")
        widths = (70, 60, 100, 70, 90, 130, 110, 160)
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", height=8)
        for c, h, w in zip(cols, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, anchor="center", width=w)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("good", foreground=GREEN)
        self.tree.tag_configure("bad", foreground=RED)
        self.tree.tag_configure("muted", foreground=GREY)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        pane.add(tf, weight=3)

        df = ttk.LabelFrame(pane, text="Detailed report", style="Card.TLabelframe", padding=6)
        self.detail = tk.Text(df, height=9, wrap="word", font=("Consolas", 10), relief="flat")
        dsb = ttk.Scrollbar(df, orient="vertical", command=self.detail.yview)
        self.detail.configure(yscrollcommand=dsb.set, state="disabled")
        self.detail.pack(side="left", fill="both", expand=True)
        dsb.pack(side="right", fill="y")
        pane.add(df, weight=2)

    # ----- run loop -----
    def start(self):
        g = self.get_g()
        if g is None:
            return
        try:
            a = parse_int(self.var_from.get(), "From")
            b = parse_int(self.var_to.get(), "To")
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if a > b:
            a, b = b, a
            self.var_from.set(str(a))
            self.var_to.set(str(b))
        if b > MAX_P:
            messagebox.showerror("Range too large", f"Numbers must be ≤ {MAX_P:,}.")
            return
        if b - a + 1 > MAX_SPAN:
            messagebox.showerror("Range too large", f"At most {MAX_SPAN:,} numbers per run.")
            return

        self.start_n, self.end_n = a, b
        self.used_g = g
        self.tree.heading("root", text=f"{g} prim. root?")
        self.used_incl = self.var_incl.get()
        self.used_verify = BATCH_VERIFY_LIMIT if self.var_verify.get() else 0
        self.results = []
        self.by_iid = {}
        self.tree.delete(*self.tree.get_children())
        self._set_detail("")
        self.lbl_summary.configure(text="")
        self.progress.configure(maximum=b - a + 1, value=0)
        self.next_n = a
        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.btn_save.configure(state="disabled")
        self.btn_full.configure(state="disabled")
        self._tick()

    def _tick(self):
        stop_at = min(self.next_n + self.CHUNK, self.end_n + 1)
        for n in range(self.next_n, stop_at):
            res = analyze(n, g=self.used_g, include_phi=self.used_incl, verify_limit=self.used_verify)
            self.results.append(res)
            self._insert(res)
        self.next_n = stop_at
        done = self.next_n - self.start_n
        self.progress.configure(value=done)
        self._update_shown()
        self.lbl_status.configure(text=f"Checked {done:,} / {self.end_n - self.start_n + 1:,} (now at {self.next_n - 1})")
        if self.next_n > self.end_n:
            self._finish("Done.")
        else:
            self._job = self.after(1, self._tick)

    def stop(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.end_n = self.next_n - 1
        self._finish("Stopped early.")

    def _finish(self, note):
        self._job = None
        self.btn_run.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        has = bool(self.results)
        self.btn_save.configure(state="normal" if has else "disabled")
        self.btn_full.configure(state="normal" if has else "disabled")
        self.lbl_status.configure(text=f"{note} Checked {len(self.results):,} numbers.")
        s = summary(self.results)
        self.lbl_summary.configure(text="  •  ".join(f"{k}: {v}" for k, v in s.items()))

    # ----- table -----
    def _insert(self, res):
        if not FILTERS[self.var_filter.get()](res):
            return
        if not res.prime:
            tag = "muted"
        elif not res.is_root:
            tag = "muted"
        else:
            tag = "good" if res.sequence_palindrome else "bad"
        root = res.is_root
        vals = (res.p, yn(res.prime), yn(root) if res.prime else "—", res.phi or "—",
                len(res.rows) if root else "—",
                yn(res.sequence_palindrome) if root else "—",
                yn(res.digit_palindrome) if root else "—",
                status(res))
        iid = self.tree.insert("", "end", values=vals, tags=(tag,))
        self.by_iid[iid] = res

    def _update_shown(self):
        self.lbl_shown.configure(
            text=f"g = {self.used_g}  •  showing {len(self.by_iid):,} of {len(self.results):,} checked")

    def _refill(self):
        self.tree.delete(*self.tree.get_children())
        self.by_iid = {}
        self._set_detail("")
        for r in self.results:
            self._insert(r)
        self._update_shown()

    def _on_select(self, _ev):
        sel = self.tree.selection()
        if sel and sel[0] in self.by_iid:
            self._set_detail(describe(self.by_iid[sel[0]], self.used_incl))

    def _set_detail(self, s):
        self.detail.configure(state="normal")
        self.detail.delete("1.0", "end")
        self.detail.insert("1.0", s)
        self.detail.configure(state="disabled")

    # ----- report -----
    def _report_text(self):
        return build_report(self.results, self.start_n, self.end_n,
                            include_phi=self.used_incl, filter_name=self.var_filter.get(),
                            g=self.used_g)

    def view_full(self):
        win = tk.Toplevel(self)
        win.title(f"Full report {self.start_n} .. {self.end_n}  (g = {self.used_g})")
        win.geometry("820x620")
        txt = tk.Text(win, wrap="none", font=("Consolas", 10))
        ys = ttk.Scrollbar(win, orient="vertical", command=txt.yview)
        xs = ttk.Scrollbar(win, orient="horizontal", command=txt.xview)
        txt.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right", fill="y")
        xs.pack(side="bottom", fill="x")
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", self._report_text())
        txt.configure(state="disabled")

    def save(self):
        path = filedialog.asksaveasfilename(
            title="Save report",
            initialfile=f"report_g{self.used_g}_{self.start_n}_{self.end_n}.txt",
            defaultextension=".txt",
            filetypes=[("Text report", "*.txt"), ("CSV (spreadsheet)", "*.csv")],
        )
        if not path:
            return
        try:
            if path.lower().endswith(".csv"):
                write_csv(apply_filter(self.results, self.var_filter.get()), path)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self._report_text())
        except OSError as e:
            messagebox.showerror("Save failed", str(e))
            return
        messagebox.showinfo("Saved", f"Report saved to:\n{path}")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Primitive Root — Order Palindrome Checker")
        self.geometry("960x720")
        self.minsize(820, 600)
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 9), foreground=GREY)
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 9, "bold"))
        style.configure("Treeview", rowheight=22)

        head = ttk.Frame(self, padding=(14, 12, 14, 0))
        head.pack(fill="x")
        ttk.Label(head, text="Is g a primitive root mod p?", style="Title.TLabel").pack(anchor="w")
        ttk.Label(head, text=FORMULA, style="Sub.TLabel").pack(anchor="w")

        gbar = ttk.Frame(head)
        gbar.pack(anchor="w", pady=(8, 0))
        ttk.Label(gbar, text="Primitive root to test, g:").pack(side="left")
        self.var_g = tk.StringVar(value=str(DEFAULT_G))
        self.entry_g = ttk.Entry(gbar, textvariable=self.var_g, width=8, font=("Consolas", 12))
        self.entry_g.pack(side="left", padx=6)
        self.entry_g.bind("<Return>", lambda e: self._g_changed(run=True))
        self.entry_g.bind("<FocusOut>", lambda e: self._g_changed())
        ttk.Label(gbar, text="(used by both tabs; press Enter to apply)", style="Sub.TLabel").pack(side="left")
        self._last_g = DEFAULT_G

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)
        self.single = SingleTab(nb, self.get_g)
        self.range = RangeTab(nb, self.get_g)
        nb.add(self.single, text="  Single number  ")
        nb.add(self.range, text="  Range  ")
        self.single.entry.focus_set()

    def get_g(self, quiet=False):
        """Current g as int (>= 2), or None after showing an error."""
        raw = self.var_g.get().strip()
        try:
            g = int(raw)
        except ValueError:
            g = None
        if g is None or g < 2:
            if not quiet:
                messagebox.showerror("Invalid g", f"g must be a whole number ≥ 2 (got “{raw}”).")
            return None
        return g

    def _g_changed(self, run=False):
        g = self.get_g(quiet=not run)
        if g is None:
            return
        if g != self._last_g:
            self._last_g = g
            self.single.refresh_g(g)
            run = True
        if run and self.single.var_p.get().strip():
            self.single.run()


if __name__ == "__main__":
    App().mainloop()
