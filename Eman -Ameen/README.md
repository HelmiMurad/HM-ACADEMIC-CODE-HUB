# Voice Neuro Indicators (`voice-neuro-indicators`)

A modular Python system for analyzing acoustic voice biomarkers (Jitter, Shimmer, HNR, and Speech Rate) to detect indicators of neurological disorders.

## Project Structure
- `data_handler.py`: Generates synthetic voice signals with `NumPy`, computes statistical metrics, and manages sample tables with `Pandas`.
- `analyzers.py`: Implements Object-Oriented Programming (`OOP`) including single, multilevel, and multiple inheritance, method overriding, and flexible risk evaluation.
- `diagnostic_search.py`: Models a diagnostic indicator tree and searches paths using Breadth-First Search (`BFS`) and Depth-First Search (`DFS`).
- `main.py`: Connects all modules and prints structured English diagnostic output.

## Installation and Execution
```bash
pip install numpy pandas
python main.py