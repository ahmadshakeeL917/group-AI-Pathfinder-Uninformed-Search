"""
========================================================
  GOOD PERFORMANCE TIME APP
  AI 2002 - Assignment 1 | Q7 | Spring 2026
  Developer : Ahmed Shakeel
  Algorithms : BFS, DFS, UCS, DLS, IDDFS, Bidirectional
========================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import heapq
import random
import math

# ─────────────────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────────────────
GRID_SIZE   = 12          # grid is GRID_SIZE x GRID_SIZE
CELL        = 48          # pixels per cell
ANIM_DELAY  = 0.04        # seconds between animation steps
DLS_LIMIT   = 8           # depth limit for DLS
DYN_PROB    = 0.04        # probability of dynamic obstacle per step

# ── COLOUR PALETTE (Dark Tech Theme) ─────────────────────
BG_DARK     = "#0A0E1A"   # main background
BG_PANEL    = "#0F1525"   # side panel
BG_CELL     = "#111827"   # empty cell
BORDER_CLR  = "#1E2D45"   # cell border

CLR_WALL    = "#1C2A3A"   # static wall  (dark navy)
CLR_DYN     = "#7C3A00"   # dynamic wall (dark orange)
CLR_START   = "#065F46"   # start        (deep teal)
CLR_TARGET  = "#7F1D1D"   # target       (deep crimson)
CLR_FRONT   = "#1D4ED8"   # frontier     (electric blue)
CLR_EXPLORE = "#4C1D95"   # explored     (deep violet)
CLR_PATH    = "#854D0E"   # path         (amber)

TXT_START   = "#34D399"   # start label
TXT_TARGET  = "#F87171"   # target label
TXT_FRONT   = "#93C5FD"
TXT_EXPLORE = "#C4B5FD"
TXT_PATH    = "#FCD34D"
TXT_WALL    = "#334155"
TXT_EMPTY   = "#1E293B"

ACCENT      = "#38BDF8"   # sky blue accent
ACCENT2     = "#818CF8"   # indigo accent
SUCCESS     = "#22C55E"
WARNING     = "#F59E0B"
DANGER      = "#EF4444"

FONT_MONO   = ("Consolas", 10, "bold")
FONT_LABEL  = ("Consolas", 11, "bold")
FONT_TITLE  = ("Consolas", 14, "bold")
FONT_SMALL  = ("Consolas",  9)

# ─────────────────────────────────────────────────────────
#  MOVEMENT DIRECTIONS (8-directional)
# ─────────────────────────────────────────────────────────
MOVES = [
    (-1,  0),   # Up
    ( 0,  1),   # Right
    ( 1,  0),   # Down
    ( 1,  1),   # Down-Right
    ( 0, -1),   # Left
    (-1, -1),   # Top-Left
    (-1,  1),   # Top-Right
    ( 1, -1),   # Down-Left
]


# ─────────────────────────────────────────────────────────
#  NODE CLASS
# ─────────────────────────────────────────────────────────
class Node:
    def __init__(self, r, c, parent=None, cost=0, depth=0):
        self.r      = r
        self.c      = c
        self.parent = parent
        self.cost   = cost
        self.depth  = depth

    def pos(self):
        return (self.r, self.c)

    # needed so heapq can compare nodes when costs are equal
    def __lt__(self, other):
        return self.cost < other.cost


# ─────────────────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────────────────
class PathfinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GOOD PERFORMANCE TIME APP")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        # State
        self.grid_data  = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self.rects      = {}
        self.labels     = {}
        self.start_pos  = None
        self.target_pos = None
        self.running    = False
        self.mode       = "Wall"
        self.step_count = 0
        self.dyn_count  = 0

        self._build_ui()
        self._draw_grid()
        self._place_defaults()

    # ══════════════════════════════════════════════════════
    #  UI BUILDING
    # ══════════════════════════════════════════════════════
    def _build_ui(self):
        # ── TOP TITLE BAR ─────────────────────────────────
        title_bar = tk.Frame(self.root, bg=BG_DARK, pady=8)
        title_bar.pack(fill=tk.X)
        tk.Label(title_bar, text="◈  GOOD PERFORMANCE TIME APP  ◈",
                 font=("Consolas", 15, "bold"), fg=ACCENT,
                 bg=BG_DARK).pack()
        tk.Label(title_bar, text="AI 2002 · Assignment 1 · Ahmed Shakeel",
                 font=FONT_SMALL, fg="#475569", bg=BG_DARK).pack()

        tk.Frame(self.root, height=1, bg=BORDER_CLR).pack(fill=tk.X)

        # ── MAIN BODY ─────────────────────────────────────
        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(fill=tk.BOTH, padx=10, pady=10)

        # Canvas
        canvas_frame = tk.Frame(body, bg=BORDER_CLR, padx=2, pady=2)
        canvas_frame.pack(side=tk.LEFT)
        self.canvas = tk.Canvas(canvas_frame,
                                width=GRID_SIZE*CELL,
                                height=GRID_SIZE*CELL,
                                bg=BG_DARK, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>",   self._on_click)
        self.canvas.bind("<B1-Motion>",  self._on_drag)
        self.canvas.bind("<Button-3>",   self._on_rclick)
        self.canvas.bind("<B3-Motion>",  self._on_rdrag)

        # Right Panel
        panel = tk.Frame(body, bg=BG_PANEL, width=220, padx=12, pady=10)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0))
        panel.pack_propagate(False)
        self._build_panel(panel)

    def _build_panel(self, panel):
        def section(text):
            tk.Frame(panel, height=1, bg=BORDER_CLR).pack(fill=tk.X, pady=(12,4))
            tk.Label(panel, text=text, font=FONT_SMALL,
                     fg="#475569", bg=BG_PANEL).pack(anchor="w")

        def btn(parent, text, cmd, fg=BG_DARK, bg=ACCENT, pady=3):
            b = tk.Button(parent, text=text, command=cmd,
                          font=FONT_MONO, fg=fg, bg=bg,
                          relief=tk.FLAT, cursor="hand2",
                          activebackground=bg, activeforeground=fg,
                          padx=6, pady=pady)
            b.pack(fill=tk.X, pady=2)
            return b

        # Title
        tk.Label(panel, text="PATHFINDER", font=FONT_TITLE,
                 fg=ACCENT, bg=BG_PANEL).pack(pady=(0,2))

        # Algorithm selector
        section("── ALGORITHM ──────────────────")
        self.algo_var = tk.StringVar(value="BFS")
        alg_names = ["BFS","DFS","UCS","DLS","IDDFS","Bidirectional"]
        alg_colors = {"BFS":"#1D4ED8","DFS":"#6D28D9","UCS":"#065F46",
                      "DLS":"#92400E","IDDFS":"#7F1D1D","Bidirectional":"#0E7490"}

        self.alg_btns = {}
        for name in alg_names:
            c = alg_colors[name]
            b = tk.Button(panel, text=name,
                          command=lambda n=name: self._select_algo(n),
                          font=FONT_MONO, fg="white", bg=c,
                          relief=tk.FLAT, cursor="hand2",
                          activebackground=c, activeforeground="white",
                          padx=6, pady=4)
            b.pack(fill=tk.X, pady=1)
            self.alg_btns[name] = b
        self._select_algo("BFS")

        # Mode buttons
        section("── EDIT MODE ──────────────────")
        mode_f = tk.Frame(panel, bg=BG_PANEL)
        mode_f.pack(fill=tk.X)
        self.mode_btns = {}
        modes = [("Wall","#1E3A5F"),("Start","#065F46"),("Target","#7F1D1D")]
        for m, c in modes:
            b = tk.Button(mode_f, text=m,
                          command=lambda x=m: self._set_mode(x),
                          font=FONT_SMALL, fg="white", bg=c,
                          relief=tk.FLAT, cursor="hand2",
                          activebackground=c, width=7)
            b.pack(side=tk.LEFT, padx=1, pady=2)
            self.mode_btns[m] = b
        self._set_mode("Wall")

        # Dynamic obstacles toggle
        section("── OPTIONS ─────────────────────")
        self.dyn_var = tk.BooleanVar(value=True)
        tk.Checkbutton(panel, text=" Dynamic Obstacles",
                       variable=self.dyn_var,
                       font=FONT_SMALL, fg=ACCENT2, bg=BG_PANEL,
                       selectcolor=BG_DARK, activebackground=BG_PANEL,
                       activeforeground=ACCENT2).pack(anchor="w")

        # Speed slider
        tk.Label(panel, text="Animation Speed:", font=FONT_SMALL,
                 fg="#94A3B8", bg=BG_PANEL).pack(anchor="w", pady=(4,0))
        self.speed_var = tk.DoubleVar(value=0.04)
        tk.Scale(panel, from_=0.001, to=0.2, resolution=0.001,
                 orient=tk.HORIZONTAL, variable=self.speed_var,
                 bg=BG_PANEL, fg=ACCENT, troughcolor=BORDER_CLR,
                 highlightthickness=0, sliderrelief=tk.FLAT,
                 length=196).pack(fill=tk.X)

        # Run / control buttons
        section("── CONTROLS ────────────────────")
        self.run_btn = btn(panel, "▶  RUN SEARCH", self._start_search,
                           fg="white", bg="#1D4ED8", pady=6)
        btn(panel, "↺  RESET GRID",   self._reset_grid,  fg="white", bg="#374151")
        btn(panel, "✕  CLEAR PATH",   self._clear_path,  fg="white", bg="#374151")
        btn(panel, "⊞  RANDOM MAZE",  self._random_maze, fg="white", bg="#374151")

        # Status / stats
        section("── STATUS ──────────────────────")
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(panel, textvariable=self.status_var,
                 font=FONT_SMALL, fg=SUCCESS, bg=BG_PANEL,
                 wraplength=196, justify=tk.LEFT).pack(anchor="w")

        self.steps_var = tk.StringVar(value="Steps : 0")
        tk.Label(panel, textvariable=self.steps_var,
                 font=FONT_SMALL, fg="#94A3B8", bg=BG_PANEL).pack(anchor="w")

        self.dyn_var2 = tk.StringVar(value="Dyn events : 0")
        tk.Label(panel, textvariable=self.dyn_var2,
                 font=FONT_SMALL, fg=WARNING, bg=BG_PANEL).pack(anchor="w")

        # Legend
        section("── LEGEND ──────────────────────")
        legend = [
            (CLR_START,   TXT_START,   "Start"),
            (CLR_TARGET,  TXT_TARGET,  "Target"),
            (CLR_WALL,    TXT_WALL,    "Wall"),
            (CLR_DYN,     "#FCA16C",   "Dynamic"),
            (CLR_FRONT,   TXT_FRONT,   "Frontier"),
            (CLR_EXPLORE, TXT_EXPLORE, "Explored"),
            (CLR_PATH,    TXT_PATH,    "Path"),
        ]
        for bg, fg, label in legend:
            row = tk.Frame(panel, bg=BG_PANEL)
            row.pack(fill=tk.X, pady=1)
            tk.Canvas(row, width=16, height=16, bg=bg,
                      highlightthickness=1,
                      highlightbackground=BORDER_CLR).pack(side=tk.LEFT, padx=(0,6))
            tk.Label(row, text=label, font=FONT_SMALL,
                     fg="#94A3B8", bg=BG_PANEL).pack(side=tk.LEFT)

    # ══════════════════════════════════════════════════════
    #  GRID DRAWING
    # ══════════════════════════════════════════════════════
    def _draw_grid(self):
        self.canvas.delete("all")
        self.rects  = {}
        self.labels = {}
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL
                y1 = r * CELL
                x2 = x1 + CELL - 1
                y2 = y1 + CELL - 1
                rect = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=BG_CELL, outline=BORDER_CLR, width=1)
                lbl = self.canvas.create_text(
                    x1 + CELL//2, y1 + CELL//2,
                    text="", font=FONT_MONO, fill=TXT_EMPTY)
                self.rects[(r,c)]  = rect
                self.labels[(r,c)] = lbl

    def _place_defaults(self):
        """Set a default start and target."""
        self._set_start(GRID_SIZE-2, 1)
        self._set_target(1, GRID_SIZE-2)

    # ══════════════════════════════════════════════════════
    #  VISUAL UPDATE HELPERS
    # ══════════════════════════════════════════════════════
    def _paint(self, r, c, bg, text="", fg=TXT_EMPTY):
        self.canvas.itemconfig(self.rects[(r,c)],  fill=bg, outline=BORDER_CLR)
        self.canvas.itemconfig(self.labels[(r,c)], text=text, fill=fg)

    def _set_start(self, r, c):
        if self.start_pos:
            pr, pc = self.start_pos
            self.grid_data[pr][pc] = 0
            self._paint(pr, pc, BG_CELL)
        self.start_pos = (r, c)
        self._paint(r, c, CLR_START, "S", TXT_START)

    def _set_target(self, r, c):
        if self.target_pos:
            pr, pc = self.target_pos
            self.grid_data[pr][pc] = 0
            self._paint(pr, pc, BG_CELL)
        self.target_pos = (r, c)
        self._paint(r, c, CLR_TARGET, "T", TXT_TARGET)

    def _refresh_cell(self, r, c):
        """Repaint a cell from grid_data."""
        v = self.grid_data[r][c]
        if   (r,c) == self.start_pos:  self._paint(r,c, CLR_START,   "S", TXT_START)
        elif (r,c) == self.target_pos: self._paint(r,c, CLR_TARGET,  "T", TXT_TARGET)
        elif v == -1:                  self._paint(r,c, CLR_WALL,    "-1", TXT_WALL)
        elif v == -2:                  self._paint(r,c, CLR_DYN,     "D",  "#FCA16C")
        else:                          self._paint(r,c, BG_CELL,     "",   TXT_EMPTY)

    # ══════════════════════════════════════════════════════
    #  INPUT HANDLERS
    # ══════════════════════════════════════════════════════
    def _cell_at(self, event):
        c = event.x // CELL
        r = event.y // CELL
        if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
            return r, c
        return None, None

    def _on_click(self, event):
        if self.running: return
        r, c = self._cell_at(event)
        if r is not None: self._handle_click(r, c)

    def _on_drag(self, event):
        if self.running: return
        r, c = self._cell_at(event)
        if r is not None and self.mode == "Wall": self._handle_click(r, c)

    def _on_rclick(self, event):
        """Right click = erase wall."""
        if self.running: return
        r, c = self._cell_at(event)
        if r is not None and (r,c) not in (self.start_pos, self.target_pos):
            self.grid_data[r][c] = 0
            self._paint(r, c, BG_CELL)

    def _on_rdrag(self, event):
        self._on_rclick(event)

    def _handle_click(self, r, c):
        if   self.mode == "Start":  self._set_start(r, c)
        elif self.mode == "Target": self._set_target(r, c)
        elif self.mode == "Wall":
            if (r,c) in (self.start_pos, self.target_pos): return
            if self.grid_data[r][c] == -1:
                self.grid_data[r][c] = 0
                self._paint(r, c, BG_CELL)
            else:
                self.grid_data[r][c] = -1
                self._paint(r, c, CLR_WALL, "-1", TXT_WALL)

    # ══════════════════════════════════════════════════════
    #  MODE / ALGO SELECTION
    # ══════════════════════════════════════════════════════
    def _set_mode(self, mode):
        self.mode = mode
        highlight = {"Wall":"#1E3A5F","Start":"#065F46","Target":"#7F1D1D"}
        for m, b in self.mode_btns.items():
            b.config(relief=tk.SUNKEN if m==mode else tk.FLAT)

    def _select_algo(self, name):
        self.algo_var = name
        for n, b in self.alg_btns.items():
            b.config(relief=tk.SUNKEN if n==name else tk.FLAT)
        if hasattr(self, "status_var"):
            self.status_var.set(f"Algorithm: {name}")

    # ══════════════════════════════════════════════════════
    #  GRID UTILITIES
    # ══════════════════════════════════════════════════════
    def _reset_grid(self):
        self.running = False
        self.grid_data = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self.start_pos  = None
        self.target_pos = None
        self.step_count = 0
        self.dyn_count  = 0
        self._draw_grid()
        self._place_defaults()
        self.status_var.set("Grid Reset")
        self.steps_var.set("Steps : 0")
        self.dyn_var2.set("Dyn events : 0")

    def _clear_path(self):
        self.step_count = 0
        self.steps_var.set("Steps : 0")
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.grid_data[r][c] in (-1,-2): continue
                self._refresh_cell(r, c)

    def _random_maze(self):
        if self.running: return
        self.grid_data = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self._draw_grid()
        self._place_defaults()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if (r,c) in (self.start_pos, self.target_pos): continue
                if random.random() < 0.28:
                    self.grid_data[r][c] = -1
                    self._paint(r, c, CLR_WALL, "-1", TXT_WALL)
        self.status_var.set("New maze generated")

    # ══════════════════════════════════════════════════════
    #  NEIGHBOUR LOGIC
    # ══════════════════════════════════════════════════════
    def _neighbors(self, node, cost_fn=None):
        result = []
        for dr, dc in MOVES:
            nr, nc = node.r+dr, node.c+dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if self.grid_data[nr][nc] not in (-1, -2):
                    c = (1.4 if dr!=0 and dc!=0 else 1.0) if cost_fn else 1
                    result.append(Node(nr, nc, node,
                                       node.cost+c, node.depth+1))
        return result

    # ══════════════════════════════════════════════════════
    #  ANIMATION STEP
    # ══════════════════════════════════════════════════════
    def _step(self, node, frontier=False):
        if not self.running: return
        r, c = node.r, node.c
        if (r,c) in (self.start_pos, self.target_pos): return

        self.step_count += 1
        self.steps_var.set(f"Steps : {self.step_count}")

        if frontier:
            self._paint(r, c, CLR_FRONT, "·", TXT_FRONT)
        else:
            self._paint(r, c, CLR_EXPLORE,
                        str(self.step_count % 100), TXT_EXPLORE)

        # Dynamic obstacle
        if self.dyn_var.get() and random.random() < DYN_PROB:
            self._spawn_dynamic()

        self.root.update()
        time.sleep(self.speed_var.get())

    def _spawn_dynamic(self):
        empties = [(r,c) for r in range(GRID_SIZE)
                         for c in range(GRID_SIZE)
                         if self.grid_data[r][c]==0
                         and (r,c) not in (self.start_pos, self.target_pos)]
        if not empties: return
        r, c = random.choice(empties)
        self.grid_data[r][c] = -2
        self._paint(r, c, CLR_DYN, "D", "#FCA16C")
        self.dyn_count += 1
        self.dyn_var2.set(f"Dyn events : {self.dyn_count}")

    # ══════════════════════════════════════════════════════
    #  PATH DRAWING
    # ══════════════════════════════════════════════════════
    def _draw_path(self, node):
        path = []
        curr = node
        while curr:
            path.append((curr.r, curr.c))
            curr = curr.parent
        path.reverse()
        for i, (r,c) in enumerate(path):
            if (r,c) in (self.start_pos, self.target_pos): continue
            self._paint(r, c, CLR_PATH, str(i), TXT_PATH)
        self.root.update()
        return len(path)

    def _draw_bipath(self, fwd_node, bwd_node):
        """Draw merged bidirectional path."""
        path_f = []
        curr = fwd_node
        while curr:
            path_f.append((curr.r, curr.c))
            curr = curr.parent
        path_f.reverse()

        path_b = []
        curr = bwd_node.parent if bwd_node.parent else None
        while curr:
            path_b.append((curr.r, curr.c))
            curr = curr.parent

        full = path_f + path_b
        for i, (r,c) in enumerate(full):
            if (r,c) in (self.start_pos, self.target_pos): continue
            self._paint(r, c, CLR_PATH, str(i), TXT_PATH)
        self.root.update()
        return len(full)

    # ══════════════════════════════════════════════════════
    #  START SEARCH
    # ══════════════════════════════════════════════════════
    def _start_search(self):
        if not self.start_pos or not self.target_pos:
            messagebox.showerror("Error",
                "Please place Start (S) and Target (T) first!")
            return
        self._clear_path()
        self.running    = True
        self.step_count = 0
        self.dyn_count  = 0
        self.run_btn.config(text="⏹  RUNNING…", bg=DANGER)
        self.root.update()

        algo = self.algo_var
        result = None
        depth  = None

        try:
            if   algo == "BFS":           result = self._bfs()
            elif algo == "DFS":           result = self._dfs()
            elif algo == "UCS":           result = self._ucs()
            elif algo == "DLS":           result = self._dls(DLS_LIMIT)
            elif algo == "IDDFS":         depth, result = self._iddfs()
            elif algo == "Bidirectional": result = self._bidirectional()
        except Exception as e:
            self.status_var.set(f"Error: {e}")

        self.running = False
        self.run_btn.config(text="▶  RUN SEARCH", bg="#1D4ED8")

        if result:
            if algo == "Bidirectional" and isinstance(result, tuple):
                plen = self._draw_bipath(result[0], result[1])
            else:
                plen = self._draw_path(result)
            msg = f"✓ Found!  Path={plen}"
            if depth is not None: msg += f"  Depth={depth}"
            self.status_var.set(msg)
        elif self.running is False:
            self.status_var.set("✗ No path found")

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 1 — BFS
    # ══════════════════════════════════════════════════════
    def _bfs(self):
        start = Node(*self.start_pos)
        queue = [start]
        visited = {self.start_pos: start}

        while queue and self.running:
            curr = queue.pop(0)          # FIFO
            if curr.pos() == self.target_pos:
                return curr
            self._step(curr)
            for nb in self._neighbors(curr):
                if nb.pos() not in visited:
                    visited[nb.pos()] = nb
                    queue.append(nb)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 2 — DFS
    # ══════════════════════════════════════════════════════
    def _dfs(self):
        start = Node(*self.start_pos)
        stack = [start]
        visited = set()

        while stack and self.running:
            curr = stack.pop()           # LIFO
            if curr.pos() in visited: continue
            visited.add(curr.pos())
            if curr.pos() == self.target_pos:
                return curr
            self._step(curr)
            for nb in reversed(self._neighbors(curr)):
                if nb.pos() not in visited:
                    stack.append(nb)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 3 — UCS
    # ══════════════════════════════════════════════════════
    def _ucs(self):
        start = Node(*self.start_pos, cost=0)
        pq = [(0, start)]
        best = {self.start_pos: 0}

        while pq and self.running:
            cost, curr = heapq.heappop(pq)
            if curr.pos() == self.target_pos:
                return curr
            if cost > best.get(curr.pos(), float('inf')):
                continue
            self._step(curr)
            for nb in self._neighbors(curr, cost_fn=True):
                if nb.cost < best.get(nb.pos(), float('inf')):
                    best[nb.pos()] = nb.cost
                    heapq.heappush(pq, (nb.cost, nb))
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 4 — DLS  (iterative stack, not recursive)
    # ══════════════════════════════════════════════════════
    def _dls(self, limit):
        start = Node(*self.start_pos)
        stack = [start]
        visited = set()

        while stack and self.running:
            curr = stack.pop()
            if curr.pos() in visited: continue
            visited.add(curr.pos())
            if curr.pos() == self.target_pos:
                return curr
            self._step(curr)
            if curr.depth < limit:
                for nb in reversed(self._neighbors(curr)):
                    if nb.pos() not in visited:
                        stack.append(nb)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 5 — IDDFS
    # ══════════════════════════════════════════════════════
    def _iddfs(self):
        for limit in range(1, GRID_SIZE*GRID_SIZE+1):
            self.status_var.set(f"IDDFS — depth limit: {limit}")
            self._clear_path()
            result = self._dls(limit)
            if result:
                return limit, result
            if not self.running:
                break
        return None, None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 6 — BIDIRECTIONAL BFS
    # ══════════════════════════════════════════════════════
    def _bidirectional(self):
        s = Node(*self.start_pos)
        t = Node(*self.target_pos)
        fq = [s];  fvis = {self.start_pos:  s}
        bq = [t];  bvis = {self.target_pos: t}

        while (fq or bq) and self.running:
            # Forward step
            if fq:
                curr = fq.pop(0)
                self._step(curr)
                if curr.pos() in bvis:
                    return (curr, bvis[curr.pos()])
                for nb in self._neighbors(curr):
                    if nb.pos() not in fvis:
                        fvis[nb.pos()] = nb
                        fq.append(nb)
            # Backward step
            if bq:
                curr = bq.pop(0)
                self._step(curr)
                if curr.pos() in fvis:
                    return (fvis[curr.pos()], curr)
                for nb in self._neighbors(curr):
                    if nb.pos() not in bvis:
                        bvis[nb.pos()] = nb
                        bq.append(nb)
        return None


# ─────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = PathfinderApp(root)
    root.mainloop()