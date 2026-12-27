# PSL Players Auction System

Data Structures semester project — live PSL player auction with 6 teams and 24 demo players.
Sections: **Dashboard, Players, Auction, About** (PSL green/gold theme).

## How to run (Windows, zero prerequisite)
1. Extract the ZIP first (never run inside WinRAR).
2. Double-click `run.bat`.
3. First run only: it installs Python + Node.js (winget) if missing, creates the
   environment and installs packages. Keep the internet on.
4. Chrome opens automatically at http://localhost:5173 when ready.
5. Later runs: just double-click `run.bat` again. Stop with `stop.bat`.

Linux/macOS: `./run.sh`

## Data Structures used
- **Max Heap** — highest bid always on top
- **Queue (FIFO)** — auction order of players
- **Stack (LIFO)** — bid history / undo
- **Hash Table** — player lookup by name (djb2, separate chaining)
- **BST** — players ordered by base price
- **Merge Sort + Binary Search** — sorting and exact search

Stack: React + Vite frontend, FastAPI + SQLite backend.
Supervisor: Muhammad Arshad, Department of Computer Science, University of Layyah.
Demo prices/budgets are sample values, not official PSL figures.
