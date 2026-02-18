"""
========================================================
  NEXTGEN PATH FINDER
  AI 2002 - Assignment 1 | Q7 | Spring 2026
  Developer : Ahmed Shakeel
  Algorithms : BFS, DFS, UCS, DLS, IDDFS, Bidirectional
========================================================
"""

import tkinter as tk
from tkinter import messagebox
import time
import heapq
import random

# ─────────────────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────────────────
GRID_SIZE   = 12          
CELL        = 50          
ANIM_DELAY  = 0.05        
DLS_LIMIT   = 8           

# ── COLOUR PALETTE ─────────────────────
BG_MAIN     = "#0B1120"   
BG_PANEL    = "#141B2D"   
BG_CELL     = "#1A2332"   
BORDER      = "#2A3447"   

CLR_WALL    = "#E63946"   # Red walls
CLR_START   = "#06FFA5"   # Bright green start
CLR_TARGET  = "#FFBE0B"   # Yellow target
CLR_FRONT   = "#3A86FF"   # Blue frontier (in queue/stack)
CLR_EXPLORE = "#8338EC"   # Purple explored (visited)
CLR_PATH    = "#FB5607"   # Orange final path

TXT_LIGHT   = "#E8F0F2"
TXT_DIM     = "#6C7A89"
ACCENT      = "#06FFA5"

FONT_TITLE  = ("Arial", 16, "bold")
FONT_NORMAL = ("Arial", 10, "bold")
FONT_SMALL  = ("Arial", 9)

# ─────────────────────────────────────────────────────────
#  MOVEMENT DIRECTIONS (Assignment Requirement)
#  EXACT ORDER: Up, Right, Bottom, Bottom-Right, Left, Top-Left
#  NOTE: Only 6 directions - NO Top-Right or Bottom-Left
# ─────────────────────────────────────────────────────────
MOVES = [
    (-1,  0),   # 1. Up
    ( 0,  1),   # 2. Right  
    ( 1,  0),   # 3. Bottom
    ( 1,  1),   # 4. Bottom-Right (Main Diagonal)
    ( 0, -1),   # 5. Left
    (-1, -1),   # 6. Top-Left (Main Diagonal)
]


# ─────────────────────────────────────────────────────────
#  NODE CLASS
# ─────────────────────────────────────────────────────────
class Node:
    def __init__(self, row, col, parent=None, cost=0, depth=0):
        self.row    = row
        self.col    = col
        self.parent = parent
        self.cost   = cost
        self.depth  = depth

    def pos(self):
        return (self.row, self.col)

    def __lt__(self, other):
        return self.cost < other.cost


# ─────────────────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────────────────
class PathfinderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXTGEN Path Finder")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(False, False)

        # Grid state
        self.grid = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self.cells = {}
        self.labels = {}
        self.start = None
        self.target = None
        self.running = False
        self.mode = "Wall"
        self.explored_count = 0

        self._setup_ui()
        self._draw_grid()
        self._set_defaults()

    # ══════════════════════════════════════════════════════
    #  UI SETUP
    # ══════════════════════════════════════════════════════
    def _setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG_MAIN, pady=10)
        header.pack(fill=tk.X)
        tk.Label(header, text="◆  NEXTGEN PATH FINDER  ◆",
                 font=FONT_TITLE, fg=ACCENT, bg=BG_MAIN).pack()
        tk.Label(header, text="AI 2002 · Uninformed Search Visualization · Ahmed Shakeel",
                 font=FONT_SMALL, fg=TXT_DIM, bg=BG_MAIN).pack()

        tk.Frame(self.root, height=2, bg=BORDER).pack(fill=tk.X)

        # Main container
        container = tk.Frame(self.root, bg=BG_MAIN)
        container.pack(padx=15, pady=15)

        # Canvas
        canvas_frame = tk.Frame(container, bg=BORDER, padx=2, pady=2)
        canvas_frame.pack(side=tk.LEFT)
        self.canvas = tk.Canvas(canvas_frame,
                                width=GRID_SIZE*CELL,
                                height=GRID_SIZE*CELL,
                                bg=BG_MAIN, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<Button-3>", self._on_right_click)

        # Control Panel
        panel = tk.Frame(container, bg=BG_PANEL, width=240, padx=15, pady=12)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(15, 0))
        panel.pack_propagate(False)
        self._build_panel(panel)

    def _build_panel(self, panel):
        def separator():
            tk.Frame(panel, height=1, bg=BORDER).pack(fill=tk.X, pady=(10, 6))

        def make_button(text, cmd, bg_color, fg_color="white"):
            btn = tk.Button(panel, text=text, command=cmd,
                            font=FONT_NORMAL, bg=bg_color, fg=fg_color,
                            relief=tk.FLAT, cursor="hand2",
                            activebackground=bg_color, activeforeground=fg_color,
                            padx=8, pady=6)
            btn.pack(fill=tk.X, pady=3)
            return btn

        # Algorithm selection
        tk.Label(panel, text="ALGORITHM", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        
        self.algo_var = tk.StringVar(value="BFS")
        algorithms = ["BFS", "DFS", "UCS", "DLS", "IDDFS", "Bidirectional"]
        algo_colors = {
            "BFS": "#1E88E5", "DFS": "#7B1FA2", "UCS": "#00897B",
            "DLS": "#E65100", "IDDFS": "#C62828", "Bidirectional": "#00695C"
        }

        self.algo_buttons = {}
        for algo in algorithms:
            btn = tk.Button(panel, text=algo,
                            command=lambda a=algo: self._select_algorithm(a),
                            font=FONT_SMALL, bg=algo_colors[algo], fg="white",
                            relief=tk.FLAT, cursor="hand2",
                            activebackground=algo_colors[algo], activeforeground="white",
                            padx=6, pady=5)
            btn.pack(fill=tk.X, pady=2)
            self.algo_buttons[algo] = btn
        self._select_algorithm("BFS")

        separator()

        # Mode selection
        tk.Label(panel, text="EDIT MODE", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        
        mode_frame = tk.Frame(panel, bg=BG_PANEL)
        mode_frame.pack(fill=tk.X)
        
        self.mode_buttons = {}
        modes = [("Wall", "#E63946"), ("Start", "#06FFA5"), ("Target", "#FFBE0B")]
        for mode_name, color in modes:
            btn = tk.Button(mode_frame, text=mode_name,
                            command=lambda m=mode_name: self._set_mode(m),
                            font=FONT_SMALL, bg=color, fg=BG_MAIN,
                            relief=tk.FLAT, cursor="hand2",
                            activebackground=color, activeforeground=BG_MAIN,
                            width=8, pady=4)
            btn.pack(side=tk.LEFT, padx=2)
            self.mode_buttons[mode_name] = btn
        self._set_mode("Wall")

        separator()

        # Animation speed
        tk.Label(panel, text="ANIMATION SPEED", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        self.speed_var = tk.DoubleVar(value=0.05)
        tk.Scale(panel, from_=0.01, to=0.2, resolution=0.01,
                 orient=tk.HORIZONTAL, variable=self.speed_var,
                 bg=BG_PANEL, fg=ACCENT, troughcolor=BORDER,
                 highlightthickness=0, sliderrelief=tk.FLAT,
                 length=210).pack(fill=tk.X)

        separator()

        # Control buttons
        tk.Label(panel, text="CONTROLS", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        
        self.run_button = make_button("▶  RUN ALGORITHM", self._run_search,
                                       "#1E88E5")
        make_button("↺  RESET GRID", self._reset_grid, "#424242")
        make_button("✕  CLEAR VISUALIZATION", self._clear_visualization, "#424242")
        make_button("⊞  GENERATE MAZE", self._generate_maze, "#424242")

        separator()

        # Statistics
        tk.Label(panel, text="STATISTICS", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        
        self.status_label = tk.Label(panel, text="Ready to start",
                                      font=FONT_SMALL, fg=ACCENT, bg=BG_PANEL,
                                      wraplength=210, justify=tk.LEFT)
        self.status_label.pack(anchor="w", pady=2)
        
        self.explored_label = tk.Label(panel, text="Nodes explored: 0",
                                        font=FONT_SMALL, fg=TXT_LIGHT, bg=BG_PANEL)
        self.explored_label.pack(anchor="w", pady=2)

        separator()

        # Legend
        tk.Label(panel, text="LEGEND", font=FONT_NORMAL,
                 fg=TXT_DIM, bg=BG_PANEL).pack(anchor="w", pady=(0, 4))
        
        legend_items = [
            (CLR_START, "Start Point (S)"),
            (CLR_TARGET, "Target Point (T)"),
            (CLR_WALL, "Wall"),
            (CLR_FRONT, "Frontier (Queue)"),
            (CLR_EXPLORE, "Explored"),
            (CLR_PATH, "Final Path"),
        ]
        for color, label in legend_items:
            row = tk.Frame(panel, bg=BG_PANEL)
            row.pack(fill=tk.X, pady=2)
            tk.Canvas(row, width=18, height=18, bg=color,
                      highlightthickness=1, highlightbackground=BORDER).pack(side=tk.LEFT, padx=(0, 8))
            tk.Label(row, text=label, font=FONT_SMALL,
                     fg=TXT_LIGHT, bg=BG_PANEL).pack(side=tk.LEFT)

    # ══════════════════════════════════════════════════════
    #  GRID DRAWING
    # ══════════════════════════════════════════════════════
    def _draw_grid(self):
        self.canvas.delete("all")
        self.cells.clear()
        self.labels.clear()
        
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL
                y1 = r * CELL
                x2 = x1 + CELL
                y2 = y1 + CELL
                
                cell = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=BG_CELL, outline=BORDER, width=1
                )
                label = self.canvas.create_text(
                    x1 + CELL//2, y1 + CELL//2,
                    text="", font=FONT_NORMAL, fill=TXT_LIGHT
                )
                self.cells[(r, c)] = cell
                self.labels[(r, c)] = label

    def _set_defaults(self):
        """Set default start and target positions"""
        self._place_start(GRID_SIZE-2, 1)
        self._place_target(1, GRID_SIZE-2)

    # ══════════════════════════════════════════════════════
    #  CELL VISUALIZATION
    # ══════════════════════════════════════════════════════
    def _paint_cell(self, row, col, color, text=""):
        self.canvas.itemconfig(self.cells[(row, col)], fill=color)
        self.canvas.itemconfig(self.labels[(row, col)], text=text)

    def _place_start(self, row, col):
        if self.start:
            pr, pc = self.start
            self.grid[pr][pc] = 0
            self._paint_cell(pr, pc, BG_CELL)
        self.start = (row, col)
        self._paint_cell(row, col, CLR_START, "S")

    def _place_target(self, row, col):
        if self.target:
            pr, pc = self.target
            self.grid[pr][pc] = 0
            self._paint_cell(pr, pc, BG_CELL)
        self.target = (row, col)
        self._paint_cell(row, col, CLR_TARGET, "T")

    def _refresh_cell(self, row, col):
        """Refresh cell based on grid state"""
        pos = (row, col)
        if pos == self.start:
            self._paint_cell(row, col, CLR_START, "S")
        elif pos == self.target:
            self._paint_cell(row, col, CLR_TARGET, "T")
        elif self.grid[row][col] == 1:
            self._paint_cell(row, col, CLR_WALL, "█")
        else:
            self._paint_cell(row, col, BG_CELL, "")

    # ══════════════════════════════════════════════════════
    #  USER INTERACTIONS
    # ══════════════════════════════════════════════════════
    def _get_cell_at(self, event):
        col = event.x // CELL
        row = event.y // CELL
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return row, col
        return None, None

    def _on_click(self, event):
        if self.running: return
        row, col = self._get_cell_at(event)
        if row is not None:
            self._handle_click(row, col)

    def _on_drag(self, event):
        if self.running: return
        row, col = self._get_cell_at(event)
        if row is not None and self.mode == "Wall":
            self._handle_click(row, col)

    def _on_right_click(self, event):
        if self.running: return
        row, col = self._get_cell_at(event)
        if row is not None and (row, col) not in (self.start, self.target):
            self.grid[row][col] = 0
            self._paint_cell(row, col, BG_CELL)

    def _handle_click(self, row, col):
        if self.mode == "Start":
            self._place_start(row, col)
        elif self.mode == "Target":
            self._place_target(row, col)
        elif self.mode == "Wall":
            if (row, col) in (self.start, self.target): return
            if self.grid[row][col] == 1:
                self.grid[row][col] = 0
                self._paint_cell(row, col, BG_CELL)
            else:
                self.grid[row][col] = 1
                self._paint_cell(row, col, CLR_WALL, "█")

    # ══════════════════════════════════════════════════════
    #  MODE & ALGORITHM SELECTION
    # ══════════════════════════════════════════════════════
    def _set_mode(self, mode):
        self.mode = mode
        for m, btn in self.mode_buttons.items():
            btn.config(relief=tk.SUNKEN if m == mode else tk.FLAT)

    def _select_algorithm(self, algo):
        self.algo_var.set(algo)
        for a, btn in self.algo_buttons.items():
            btn.config(relief=tk.SUNKEN if a == algo else tk.FLAT)
        if hasattr(self, 'status_label'):
            self.status_label.config(text=f"Selected: {algo}")

    # ══════════════════════════════════════════════════════
    #  GRID OPERATIONS
    # ══════════════════════════════════════════════════════
    def _reset_grid(self):
        self.running = False
        self.grid = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self.start = None
        self.target = None
        self.explored_count = 0
        self._draw_grid()
        self._set_defaults()
        self.status_label.config(text="Grid reset")
        self.explored_label.config(text="Nodes explored: 0")

    def _clear_visualization(self):
        self.explored_count = 0
        self.explored_label.config(text="Nodes explored: 0")
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.grid[r][c] != 1:
                    self._refresh_cell(r, c)

    def _generate_maze(self):
        if self.running: return
        self.grid = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        self._draw_grid()
        self._set_defaults()
        
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if (r, c) in (self.start, self.target): continue
                if random.random() < 0.25:
                    self.grid[r][c] = 1
                    self._paint_cell(r, c, CLR_WALL, "█")
        self.status_label.config(text="Maze generated")

    # ══════════════════════════════════════════════════════
    #  NEIGHBOR GENERATION
    # ══════════════════════════════════════════════════════
    def _get_neighbors(self, node, use_cost=False):
        neighbors = []
        for dr, dc in MOVES:
            nr, nc = node.row + dr, node.col + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if self.grid[nr][nc] != 1:
                    cost_add = 1.414 if (dr != 0 and dc != 0) else 1.0
                    cost = node.cost + (cost_add if use_cost else 1)
                    neighbors.append(Node(nr, nc, node, cost, node.depth + 1))
        return neighbors

    # ══════════════════════════════════════════════════════
    #  VISUALIZATION STEP
    # ══════════════════════════════════════════════════════
    def _visualize_step(self, node, is_frontier=False):
        if not self.running: return
        row, col = node.pos()
        if (row, col) in (self.start, self.target): return

        self.explored_count += 1
        self.explored_label.config(text=f"Nodes explored: {self.explored_count}")

        if is_frontier:
            self._paint_cell(row, col, CLR_FRONT, "·")
        else:
            self._paint_cell(row, col, CLR_EXPLORE, "✓")

        self.root.update()
        time.sleep(self.speed_var.get())

    # ══════════════════════════════════════════════════════
    #  PATH RECONSTRUCTION
    # ══════════════════════════════════════════════════════
    def _draw_path(self, node):
        path = []
        current = node
        while current:
            path.append(current.pos())
            current = current.parent
        path.reverse()

        for row, col in path:
            if (row, col) not in (self.start, self.target):
                self._paint_cell(row, col, CLR_PATH, "◆")
                self.root.update()
                time.sleep(0.02)
        return len(path)

    def _draw_bidirectional_path(self, fwd_node, bwd_node):
        # Forward path
        fwd_path = []
        current = fwd_node
        while current:
            fwd_path.append(current.pos())
            current = current.parent
        fwd_path.reverse()

        # Backward path
        bwd_path = []
        current = bwd_node.parent if bwd_node.parent else None
        while current:
            bwd_path.append(current.pos())
            current = current.parent

        full_path = fwd_path + bwd_path
        for row, col in full_path:
            if (row, col) not in (self.start, self.target):
                self._paint_cell(row, col, CLR_PATH, "◆")
                self.root.update()
                time.sleep(0.02)
        return len(full_path)

    # ══════════════════════════════════════════════════════
    #  RUN SEARCH
    # ══════════════════════════════════════════════════════
    def _run_search(self):
        if not self.start or not self.target:
            messagebox.showerror("Error", "Please place Start and Target points!")
            return

        self._clear_visualization()
        self.running = True
        self.explored_count = 0
        self.run_button.config(text="⏹  RUNNING...", bg="#C62828")
        self.root.update()

        algo = self.algo_var.get()
        result = None
        depth_limit = None

        try:
            if algo == "BFS":
                result = self._bfs()
            elif algo == "DFS":
                result = self._dfs()
            elif algo == "UCS":
                result = self._ucs()
            elif algo == "DLS":
                result = self._dls(DLS_LIMIT)
            elif algo == "IDDFS":
                depth_limit, result = self._iddfs()
            elif algo == "Bidirectional":
                result = self._bidirectional()
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}")

        self.running = False
        self.run_button.config(text="▶  RUN ALGORITHM", bg="#1E88E5")

        if result:
            if algo == "Bidirectional" and isinstance(result, tuple):
                path_len = self._draw_bidirectional_path(result[0], result[1])
            else:
                path_len = self._draw_path(result)
            
            msg = f"✓ Path found! Length: {path_len}"
            if depth_limit: msg += f" (Depth: {depth_limit})"
            self.status_label.config(text=msg, fg="#06FFA5")
        else:
            self.status_label.config(text="✗ No path found", fg="#E63946")

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 1: BFS
    # ══════════════════════════════════════════════════════
    def _bfs(self):
        start_node = Node(*self.start)
        queue = [start_node]
        visited = {self.start: start_node}

        while queue and self.running:
            current = queue.pop(0)
            if current.pos() == self.target:
                return current
            
            self._visualize_step(current, is_frontier=False)
            
            for neighbor in self._get_neighbors(current):
                if neighbor.pos() not in visited:
                    visited[neighbor.pos()] = neighbor
                    queue.append(neighbor)
                    self._visualize_step(neighbor, is_frontier=True)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 2: DFS
    # ══════════════════════════════════════════════════════
    def _dfs(self):
        start_node = Node(*self.start)
        stack = [start_node]
        visited = set()

        while stack and self.running:
            current = stack.pop()
            if current.pos() in visited:
                continue
            
            visited.add(current.pos())
            if current.pos() == self.target:
                return current
            
            self._visualize_step(current, is_frontier=False)
            
            for neighbor in reversed(self._get_neighbors(current)):
                if neighbor.pos() not in visited:
                    stack.append(neighbor)
                    self._visualize_step(neighbor, is_frontier=True)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 3: UCS
    # ══════════════════════════════════════════════════════
    def _ucs(self):
        start_node = Node(*self.start, cost=0)
        pq = [(0, start_node)]
        best_cost = {self.start: 0}

        while pq and self.running:
            cost, current = heapq.heappop(pq)
            if current.pos() == self.target:
                return current
            
            if cost > best_cost.get(current.pos(), float('inf')):
                continue
            
            self._visualize_step(current, is_frontier=False)
            
            for neighbor in self._get_neighbors(current, use_cost=True):
                if neighbor.cost < best_cost.get(neighbor.pos(), float('inf')):
                    best_cost[neighbor.pos()] = neighbor.cost
                    heapq.heappush(pq, (neighbor.cost, neighbor))
                    self._visualize_step(neighbor, is_frontier=True)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 4: DLS
    # ══════════════════════════════════════════════════════
    def _dls(self, depth_limit):
        start_node = Node(*self.start)
        stack = [start_node]
        visited = set()

        while stack and self.running:
            current = stack.pop()
            if current.pos() in visited:
                continue
            
            visited.add(current.pos())
            if current.pos() == self.target:
                return current
            
            self._visualize_step(current, is_frontier=False)
            
            if current.depth < depth_limit:
                for neighbor in reversed(self._get_neighbors(current)):
                    if neighbor.pos() not in visited:
                        stack.append(neighbor)
                        self._visualize_step(neighbor, is_frontier=True)
        return None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 5: IDDFS
    # ══════════════════════════════════════════════════════
    def _iddfs(self):
        for limit in range(1, GRID_SIZE * GRID_SIZE):
            self.status_label.config(text=f"IDDFS - Depth limit: {limit}")
            self._clear_visualization()
            result = self._dls(limit)
            if result:
                return limit, result
            if not self.running:
                break
        return None, None

    # ══════════════════════════════════════════════════════
    #  ALGORITHM 6: BIDIRECTIONAL BFS
    # ══════════════════════════════════════════════════════
    def _bidirectional(self):
        start_node = Node(*self.start)
        target_node = Node(*self.target)
        
        fwd_queue = [start_node]
        bwd_queue = [target_node]
        fwd_visited = {self.start: start_node}
        bwd_visited = {self.target: target_node}

        while (fwd_queue or bwd_queue) and self.running:
            # Forward search
            if fwd_queue:
                current = fwd_queue.pop(0)
                self._visualize_step(current, is_frontier=False)
                
                if current.pos() in bwd_visited:
                    return (current, bwd_visited[current.pos()])
                
                for neighbor in self._get_neighbors(current):
                    if neighbor.pos() not in fwd_visited:
                        fwd_visited[neighbor.pos()] = neighbor
                        fwd_queue.append(neighbor)
                        self._visualize_step(neighbor, is_frontier=True)

            # Backward search
            if bwd_queue:
                current = bwd_queue.pop(0)
                self._visualize_step(current, is_frontier=False)
                
                if current.pos() in fwd_visited:
                    return (fwd_visited[current.pos()], current)
                
                for neighbor in self._get_neighbors(current):
                    if neighbor.pos() not in bwd_visited:
                        bwd_visited[neighbor.pos()] = neighbor
                        bwd_queue.append(neighbor)
                        self._visualize_step(neighbor, is_frontier=True)
        
        return None


# ─────────────────────────────────────────────────────────
#  MAIN ENTRY POINT
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = PathfinderGUI(root)
    root.mainloop()
