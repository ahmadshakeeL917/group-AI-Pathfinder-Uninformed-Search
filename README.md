# 🔍 NEXTGEN PATH FINDER

**AI 2002 - Artificial Intelligence | Assignment 1 | Spring 2026**  
**Developer:** Ahmed Shakeel 

---

## 📋 Overview

NEXTGEN Path Finder is an interactive GUI-based pathfinding visualizer that demonstrates how different uninformed search algorithms explore a grid environment. This project implements and visualizes six fundamental search strategies navigating from a Start Point (S) to a Target Point (T) while avoiding obstacles.

### ✨ Key Features

- **6 Uninformed Search Algorithms:**
  - Breadth-First Search (BFS)
  - Depth-First Search (DFS)
  - Uniform-Cost Search (UCS)
  - Depth-Limited Search (DLS)
  - Iterative Deepening DFS (IDDFS)
  - Bidirectional Search

- **Interactive Visualization:**
  - Step-by-step animation of algorithm execution
  - Clear distinction between frontier and explored nodes
  - Final path highlighting
  - Adjustable animation speed

- **User-Friendly Interface:**
  - Click-and-drag to draw/erase walls
  - Easy placement of start and target points
  - Random maze generation
  - Clean, modern dark-themed UI

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.7 or higher
- tkinter (usually comes with Python)

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/nextgen-pathfinder.git
   cd nextgen-pathfinder
   ```

2. **Check Python version:**
   ```bash
   python --version
   # or
   python3 --version
   ```

3. **Install dependencies (if needed):**
   ```bash
   # tkinter usually comes with Python, but if not:
   
   # Ubuntu/Debian:
   sudo apt-get install python3-tk
   
   # macOS:
   # tkinter comes with Python from python.org
   
   # Windows:
   # tkinter comes with standard Python installer
   ```

4. **Run the application:**
   ```bash
   python nextgen_pathfinder.py
   # or
   python3 nextgen_pathfinder.py
   ```

---

## 🎮 How to Use

### Basic Operations

1. **Placing Start & Target:**
   - Click "Start" button in Edit Mode
   - Click on grid to place start point (S)
   - Click "Target" button
   - Click on grid to place target point (T)

2. **Drawing Walls:**
   - Click "Wall" button in Edit Mode
   - Click and drag on grid to draw walls
   - Right-click to erase walls

3. **Running Algorithms:**
   - Select an algorithm from the list
   - Adjust animation speed if needed
   - Click "▶ RUN ALGORITHM"
   - Watch the visualization!

4. **Other Controls:**
   - **Generate Maze:** Creates random obstacles
   - **Clear Visualization:** Removes explored nodes and path
   - **Reset Grid:** Clears everything and starts fresh

### Understanding the Visualization

| Color | Meaning |
|-------|---------|
| 🟢 Green (S) | Start Point |
| 🟡 Yellow (T) | Target Point |
| 🔴 Red (█) | Wall/Obstacle |
| 🔵 Blue (·) | Frontier (nodes in queue/stack) |
| 🟣 Purple (✓) | Explored (already visited) |
| 🟠 Orange (◆) | Final Path |

---

## 🧮 Algorithm Details

### 1. Breadth-First Search (BFS)
- **Data Structure:** Queue (FIFO)
- **Completeness:** Yes
- **Optimality:** Yes (for unweighted graphs)
- **Time Complexity:** O(V + E)
- **Space Complexity:** O(V)

### 2. Depth-First Search (DFS)
- **Data Structure:** Stack (LIFO)
- **Completeness:** No (can get stuck in infinite loops)
- **Optimality:** No
- **Time Complexity:** O(V + E)
- **Space Complexity:** O(h) where h is max depth

### 3. Uniform-Cost Search (UCS)
- **Data Structure:** Priority Queue (min-heap)
- **Completeness:** Yes
- **Optimality:** Yes
- **Time Complexity:** O(b^(1+⌊C*/ε⌋))
- **Space Complexity:** O(b^(1+⌊C*/ε⌋))
- **Note:** Diagonal moves cost 1.414, straight moves cost 1.0

### 4. Depth-Limited Search (DLS)
- **Data Structure:** Stack with depth limit
- **Completeness:** No
- **Optimality:** No
- **Time Complexity:** O(b^l) where l is depth limit
- **Space Complexity:** O(bl)
- **Depth Limit:** 8 levels

### 5. Iterative Deepening DFS (IDDFS)
- **Data Structure:** Stack with increasing depth limits
- **Completeness:** Yes
- **Optimality:** Yes (for unweighted graphs)
- **Time Complexity:** O(b^d)
- **Space Complexity:** O(bd)

### 6. Bidirectional Search
- **Data Structure:** Two queues (forward & backward)
- **Completeness:** Yes
- **Optimality:** Yes
- **Time Complexity:** O(b^(d/2))
- **Space Complexity:** O(b^(d/2))

---

## 📐 Movement Directions

The algorithm follows a strict clockwise order with **6 directions only**:

1. Up (-1, 0)
2. Right (0, 1)
3. Bottom (1, 0)
4. Bottom-Right (1, 1) - Main Diagonal
5. Left (0, -1)
6. Top-Left (-1, -1) - Main Diagonal

**Note:** Top-Right and Bottom-Left diagonals are excluded as per assignment requirements.

---

## 🗂️ Project Structure

```
nextgen-pathfinder/
├── nextgen_pathfinder.py    # Main application file
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── screenshots/              # Algorithm visualization screenshots
│   ├── bfs_best.png
│   ├── bfs_worst.png
│   ├── dfs_best.png
│   ├── dfs_worst.png
│   └── ...
└── report/
    └── AI_A1_22F_XXXX_Report.pdf
```

---

## 📊 Performance Comparison

| Algorithm | Best Case | Worst Case | Memory Usage | Path Quality |
|-----------|-----------|------------|--------------|--------------|
| BFS | Fast, direct path | Explores many nodes | High | Optimal |
| DFS | Can be lucky | Very slow | Low | Non-optimal |
| UCS | Considers cost | Explores many nodes | High | Optimal |
| DLS | Fast if within limit | May not find path | Low | Non-optimal |
| IDDFS | Good balance | Slower than BFS | Low | Optimal |
| Bidirectional | Very fast | Moderate | Moderate | Optimal |

---

## 🐛 Known Issues & Limitations

- Grid size is fixed at 12x12 (can be modified in code)
- No support for moving obstacles during search
- Animation speed depends on system performance

---

## 🔮 Future Enhancements

- [ ] Add A* and Greedy Best-First Search
- [ ] Variable grid sizes
- [ ] Save/load maze configurations
- [ ] Export visualization as GIF
- [ ] Statistics comparison between algorithms
- [ ] Custom cost functions for different terrains

---

## 📚 References

- Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.)
- Cormen, T. H., et al. (2009). *Introduction to Algorithms* (3rd ed.)
- Course Material: AI 2002 - Artificial Intelligence, Spring 2026

---

## 📝 Academic Integrity

This project was developed as part of AI 2002 coursework. The code is original work by Ahmed Shakeel with understanding of all implemented algorithms. AI tools were used as learning aids to understand concepts, not to generate solutions without comprehension.

---

## 📄 License

This project is submitted as academic coursework for AI 2002, Spring 2026.  
For educational purposes only.

---

## 👤 Contact

**Ahmed Shakeel**

---

## 🙏 Acknowledgments

- Course TAs for guidance and support
- Python tkinter documentation
- AI community for algorithm resources

---

**⭐ If you found this project helpful, please star the repository!**
