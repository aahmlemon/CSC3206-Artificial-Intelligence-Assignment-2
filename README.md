# Hexagonal Grid Treasure Hunter 💎

A Python-based pathfinding simulation that implements the **A* (A-Star) Search Algorithm** on a hexagonal grid. The agent is tasked with collecting all treasures in the environment while navigating obstacles, avoiding traps, and utilizing rewards to optimize movement costs.

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Game Mechanics](#game-mechanics)
- [Installation](#installation)
- [Usage](#usage)
- [Algorithm Details](#algorithm-details)

## 🧐 Overview
This project simulates an autonomous agent traversing a hex grid. Unlike standard pathfinding which usually calculates distance based on steps, this simulation calculates **Cost** based on the agent's current physical state:

$$
\text{Cost} = \frac{\text{Energy Multiplier}}{\text{Speed Multiplier}}
$$

The agent must plan a route that minimizes this cost, deciding whether it is worth taking a detour to pick up a "Reward" (which improves stats) before heading to the "Treasure."

## ✨ Features
- **Hexagonal Grid System:** Implements "even-q" vertical layout logic with precise coordinate geometry.
- **A* Search Algorithm:** Uses a priority queue and a custom heuristic to find the optimal path.
- **Dynamic State Space:** The pathfinding considers the order of operations—state variables (Speed and Energy) change permanently when triggers are hit.
- **Visualization:** Uses `matplotlib` to render the grid, obstacles, items, and the final calculated path.

## 🎮 Game Mechanics

### Items & Colors
| Item | Color | Description |
| :--- | :--- | :--- |
| **Treasure** | Orange (`#ffb74c`) | The target objectives. The agent must collect all of these. |
| **Reward** | Teal (`#4cb6ac`) | Beneficial items that improve movement efficiency. |
| **Trap** | Purple (`#ce93d8`) | Harmful items that degrade movement efficiency. |
| **Obstacle** | Grey | Impassable walls. |

### Effects
* **Reward 1:** Energy usage halved (0.5x).
* **Reward 2:** Speed doubled (2.0x).
* **Trap 1:** Energy usage doubled (2.0x).
* **Trap 2:** Speed halved (0.5x).
* **Trap 3:** "Sliding" Trap. Pushes the agent 2 tiles in the direction they were traveling.
* **Trap 4:** Game Over (Blocks path completely).

## ⚙️ Installation

To run this simulation, you need Python installed along with `matplotlib` and `numpy`.

1. Clone this repository.
2. Install dependencies:
   ```bash
   pip install matplotlib numpy

## 🚀 Usage

To run the simulation, simply execute the main script:

```bash
python main.py
```

## 🧠 Algorithm Details

### The Agent State
Because the "cost" of movement changes based on history (e.g., did I step on a trap 5 steps ago?), the A* algorithm does not just track the current cell. It tracks a snapshot of the agent:
* **Position:** $(Row, Col)$
* **Multipliers:** Current Energy and Speed values.
* **Inventory:** Set of collected treasures (Travelings Salesman Problem).
* **History:** Set of triggered rewards/traps (to prevent infinite looping on rewards).

### The Heuristic Function
To ensure the A* is efficient, the heuristic $h(n)$ estimates the remaining cost to finish. It considers two scenarios and takes the minimum:
1.  **Direct Path:** Distance to the nearest treasure $\times$ Current Cost.
2.  **Investment Path:** Distance to a Reward + Distance from Reward to Treasure (factoring in the *improved* stats after picking up the reward).

This allows the agent to recognize that walking *away* from the treasure to grab a speed boost might actually be faster in the long run.


