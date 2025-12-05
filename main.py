import time
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import math
import numpy as np
import heapq
from itertools import count


class Hexa:
    """
    Object representation for a hexagonal cell in the grid
    """
    def __init__(self, label=(0, 0)):
        """
        Default constructor for the cell
        :param label: Coordinates in even-q vertical layout
        """
        self.label = label  # (row, col)
        self.colour = "white"
        self.block = False
        self.treasure: bool = False
        self.trap: int = 0
        self.reward: int = 0

        self.top = None
        self.top_right = None
        self.bot_right = None
        self.bot = None
        self.bot_left = None
        self.top_left = None

    def __str__(self):
        """
        Casts the object to a string when str(Hexa) is called
        :return: Returns the label/coordinates
        """
        return f"Label: {self.label}\n"


def grid_maker(row: int, col: int):
    """
    To make the grid. Automates the way to create the connections between the cells
    :param row: How many cells per row (Width)
    :param col: How many cells per column (Height)
    :return: Returns a grid of interconnected Hexa objects
    """
    grid = []

    for j in range(row):
        col_arr = []
        for i in range(col):
            col_arr.append(Hexa((j, i)))

        for i in range(col - 1):
            if i % 2 == 0:
                col_arr[i].top_right = col_arr[i + 1]
                col_arr[i + 1].bot_left = col_arr[i]
            else:
                col_arr[i].bot_right = col_arr[i + 1]
                col_arr[i + 1].top_left = col_arr[i]

        grid.append(col_arr)

    for j in range(1, row):
        for i in range(col):
            grid[j][i].top = grid[j - 1][i]
            grid[j - 1][i].bot = grid[j][i]

            if i % 2 != 0:
                if i - 1 >= 0:
                    grid[j][i].top_left = grid[j - 1][i - 1]
                    grid[j - 1][i - 1].bot_right = grid[j][i]

                if i + 1 < col:
                    grid[j][i].top_right = grid[j - 1][i + 1]
                    grid[j - 1][i + 1].bot_left = grid[j][i]

    return grid


def hex_distance(a: Hexa, b: Hexa):
    """
    To find the direct distance between two cells using Manhattan Distance formula
    :param a: The first Hexa object
    :param b: The second Hexa object
    :return: Returns the absolute distance between two cells
    """
    r1, q1 = a.label[0], a.label[1]
    r2, q2 = b.label[0], b.label[1]

    x1 = q1
    z1 = r1 - (q1 // 2)
    y1 = -x1 - z1

    x2 = q2
    z2 = r2 - (q2 // 2)
    y2 = -x2 - z2

    return (abs(x1 - x2) + abs(y1 - y2) + abs(z1 - z2)) // 2


def cell_treasure(cell: Hexa):
    """
    Changes the attributes in a cell so that it becomes a treasure cell and has an orange colour
    :param cell: The cell to change
    :return: Returns nothing since the Hex is changed at the address
    """
    cell.treasure = True
    cell.colour = "#ffb74c"


def cell_reward(cell: Hexa, num: int):
    """
    Changes the attributes in a cell so that it becomes a reward cell and has a teal colour
    :param cell: The cell to change
    :param num: Determines which reward it is
    :return: Returns nothing since the Hex is changed at the address
    """
    cell.reward = num
    cell.colour = "#4cb6ac"


def cell_trap(cell: Hexa, num: int):
    """
    Changes the attributes in a cell so that it becomes a trap cell and has a purple colour
    :param cell: The cell to change
    :param num: Determines which trap it is
    :return: Returns nothing since the hex is changed at the address
    """
    cell.trap = num
    cell.colour = "#ce93d8"


def cell_empty(cell: Hexa):
    """
    Empties the cell and returns it to a "normal" state
    :param cell: The cell to change
    :return: Returns nothing since the hex is changed at the address
    """
    cell.treasure = False
    cell.reward = 0
    cell.trap = 0
    cell.colour = "white"


def get_treasure_cells(grid):
    """
    Gets all the treasure cells in the grid
    :param grid: To search the grid containing the treasures
    :return: Returns a list of Hexa objects that has a treasure attribute
    """
    treasure_cells = []
    for row in grid:
        for cell in row:
            if cell.treasure:
                treasure_cells.append(cell)

    return treasure_cells


def get_reward_cells(grid):
    """
    Gets all the reward cells in the grid
    :param grid: To search the grid containing the rewards
    :return: Returns a list of Hexa objects that has a reward attribute
    """
    reward_cells = []
    for row in grid:
        for cell in row:
            if cell.reward:
                reward_cells.append(cell)

    return reward_cells


def get_trap_cells(grid):
    """
    Gets all the trap cell in the grid
    :param grid: To search the grid containing the traps
    :return: Returns a list of Hexa objects that has a trap attribute
    """
    trap_cells = []
    for row in grid:
        for cell in row:
            if cell.trap:
                trap_cells.append(cell)

    return trap_cells


def hex_even_q(row, col, size, total_rows):
    """
    Helper function to draw the grid on the plot. Finds the "center" of each cell in the grid
    :param row: Row coordinate of the cell
    :param col: Column coordinate of the cell
    :param size: Size of the Hexagonal cell in the plot
    :param total_rows: The width of the grid
    :return: Returns the x, y coordinates that would represent it on the plot
    """
    r_plot, q_plot = total_rows - 1 - row, col
    x = size * 3 / 2 * q_plot
    y = size * math.sqrt(3) * (r_plot - 0.5 * (q_plot % 2))
    return x, y


def draw_flat_hex(ax, x, y, size, facecolor='white', edgecolor='black'):
    """
    Helper function to draw the grid on the plot. Draws the actual hexagon in the grid
    :param ax: The subplot to draw on
    :param x: The x coordinate in the plot
    :param y: The y coordinate in the plot
    :param size: The size of the hexagon in the plot
    :param facecolor: The colour inside the hexagon
    :param edgecolor: The colour of the edges in the hexagon
    :return: Returns nothing, but draws the hexagon on the grid
    """
    angles = [math.radians(60 * i) for i in range(6)]
    scale = 0.9
    points = [(x + size * scale * math.cos(a), y + size * scale * math.sin(a)) for a in angles]
    points = np.array(points)
    hex_patch = patches.Polygon(points, closed=True, edgecolor=edgecolor, facecolor=facecolor)
    ax.add_patch(hex_patch)


def get_edge_point(x, y, size, angle_deg, scale=1.0):
    """
    Helper function to draw the grid on the plot. Draws the connection between the cells on the grid
    :param x: The x coordinate of the cell on the plot
    :param y: The y coordinate of the cell on the plot
    :param size: The size of the hexagon on the plot
    :param angle_deg: The angle of where the connection is placed (top, top right, bot right, etc.)
    :param scale: How big the line should be
    :return: Returns nothing, but draws the lines between the hexagons to show a connection
    """
    angle_rad = math.radians(angle_deg)
    return (x + size * scale * math.cos(angle_rad),
            y + size * scale * math.sin(angle_rad))


def draw_grid(grid, size=1, path_data=None):
    """
    Draws the hexagonal grid on the plot
    :param grid: The list representation of the list
    :param size: The size of how big the grid should be on the plot
    :param path_data: The path that should be drawn on the grid
    :return: Returns nothing, but draws and shows the plot
    """
    fig, ax = plt.subplots(figsize=(12, 12))
    ax.set_aspect('equal')

    direction_angles = {
        'top': 90,
        'top_right': 30,
        'bot_right': -30,
        'bot': -90,
        'bot_left': -150,
        'top_left': 150,
    }

    positions = {}
    total_rows = len(grid)

    # Draws the hexagons themselves
    for row_idx, row in enumerate(grid):
        for col_idx, cell in enumerate(row):
            x, y = hex_even_q(row_idx - 1, col_idx - 1, size, total_rows)  # Not sure why but you have to minus one here
            positions[cell] = (x, y)
            font_size = 12
            draw_flat_hex(ax, x, y, size, facecolor=cell.colour)
            if cell.trap:
                ax.text(x, y, f"{cell.label}\nTrap {cell.trap}", ha='center', va='center', fontsize=font_size)
            elif cell.reward:
                ax.text(x, y, f"{cell.label}\nReward {cell.reward}", ha='center', va='center', fontsize=font_size)
            else:
                ax.text(x, y, f"{cell.label}", ha='center', va='center', fontsize=font_size)

    # Draws the connections between the hexagons
    for cell in positions:
        x1, y1 = positions[cell]
        for direction in direction_angles:
            neighbor = getattr(cell, direction)
            if neighbor and neighbor in positions and cell.label < neighbor.label:
                x2, y2 = positions[neighbor]
                angle = direction_angles[direction]
                p1 = get_edge_point(x1, y1, size * 0.9, angle)
                p2 = get_edge_point(x2, y2, size * 0.9, (angle + 180) % 360)
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='gray', linewidth=1, zorder=1)

    # Draws the path if provided, if not it just draws the grid
    if path_data:
        current_color = "blue"

        for trip_type, path in path_data:
            path_coords = [positions[cell] for cell in path]
            xs, ys = zip(*path_coords)

            ax.plot(xs, ys, color=current_color, linewidth=3, marker='o', markersize=5, zorder=5)
            for i in range(len(xs) - 1):
                ax.arrow(xs[i], ys[i], xs[i + 1] - xs[i], ys[i + 1] - ys[i],
                         head_width=0.1 * size, head_length=0.1 * size, fc=current_color, ec=current_color,
                         length_includes_head=True, zorder=6)

    plt.suptitle(path_data[0][0], fontsize=32)
    plt.axis('off')
    plt.show()


def block(row: int, col: int, colour: str, grid: list[list[Hexa]]):
    """
    Function to disconnect the connections in a hexagonal cell, to make it an obstacle
    :param row: The row coordinate of the hexagonal cell
    :param col: The column coordinate of the hexagonal cell
    :param colour: What colour to represent the obstacle as
    :param grid: The grid where the cell is located
    :return: Returns nothing, but terminates the connections in a cell
    """
    cell = grid[row][col]
    cell.colour = colour
    cell.block = True
    for direction in ["top", "top_right", "bot_right", "bot", "bot_left", "top_left"]:
        neighbour = getattr(cell, direction)
        if cell.top is not None and direction == "top":
            neighbour.bot = None
            cell.top = None
        elif cell.top_right is not None and direction == "top_right":
            neighbour.bot_left = None
            cell.top_right = None
        elif cell.bot_right is not None and direction == "bot_right":
            neighbour.top_left = None
            cell.bot_right = None
        elif cell.bot is not None and direction == "bot":
            neighbour.top = None
            cell.bot = None
        elif cell.bot_left is not None and direction == "bot_left":
            neighbour.top_right = None
            cell.bot_left = None
        elif cell.top_left is not None and direction == "top_left":
            neighbour.bot_right = None
            cell.top_left = None


def setup_grip():
    """
    Sets up the grid according to the assignment specifications
    :return: Returns a list of a list of Hexa objects
    """
    grey = "#7F7F7F"

    g = grid_maker(6, 10)

    # Obstacles
    block(1, 8, grey, g)
    block(4, 7, grey, g)
    block(3, 6, grey, g)
    block(4, 6, grey, g)
    block(2, 4, grey, g)
    block(4, 4, grey, g)
    block(3, 3, grey, g)
    block(2, 2, grey, g)
    block(3, 0, grey, g)

    # Traps
    cell_trap(g[1][1], 2)
    cell_trap(g[1][3], 4)
    cell_trap(g[1][6], 3)
    cell_trap(g[3][5], 3)
    cell_trap(g[2][8], 1)
    cell_trap(g[4][2], 2)

    # Treasures
    cell_treasure(g[1][4])
    cell_treasure(g[3][7])
    cell_treasure(g[3][9])
    cell_treasure(g[4][3])

    # Rewards
    cell_reward(g[3][1], 1)
    cell_reward(g[0][4], 1)
    cell_reward(g[2][7], 2)
    cell_reward(g[5][5], 2)

    return g


class AgentState:
    def __init__(self, position: Hexa, energy_multiplier=1.0, speed_multiplier=1.0,
                 path=None, cost=0, path_final=None, previous_direction=None):
        """
        Agent to track the state during expansion
        :param position: Hexa coordinates in the grid
        :param energy_multiplier: Current energy multiplier
        :param speed_multiplier: Current speed multiplier
        :param path: List of coordinates taken by the agent in the grid
        :param cost: The total cost of the agent according to the path taken so far
        :param path_final: Contains the final information that would be taken by the agent
        :param previous_direction: The previous direction that the agent took
        """
        self.position = position
        self.energy_multiplier = energy_multiplier
        self.speed_multiplier = speed_multiplier
        self.path = path or [position]
        self.cost = cost
        self.previous_direction = previous_direction

        if path_final is None:
            self.path_info = [{
                'cell': position,
                'cost': cost,
                'energy': energy_multiplier,
                'speed': speed_multiplier,
                'from_dir': previous_direction,
                'event': None,
                'time_taken': 0.0
            }]
        else:
            self.path_info = path_final

        # Tracks sets as before
        self.collected_treasures = frozenset()
        self.triggered_cells = frozenset()
        self.collected_treasures = frozenset()
        self.triggered_cells = frozenset()

    def clone(self):
        """
        Clones the current agent so that state expansion would be easier
        :return:
        """
        cloned = AgentState(
            position=self.position,
            energy_multiplier=self.energy_multiplier,
            speed_multiplier=self.speed_multiplier,
            path=self.path[:],
            cost=self.cost,
            path_final=[step.copy() for step in self.path_info],
            previous_direction=self.previous_direction
        )
        # Ensure custom attributes are also cloned
        cloned.collected_treasures = self.collected_treasures
        cloned.triggered_cells = self.triggered_cells
        return cloned

    def __lt__(self, other):
        """
        Checks to see if the current object is less than the other object
        :param other: Different agent state
        :return: Returns true if current cost is less than the others cost
        """
        return self.cost < other.cost

    def __eq__(self, other):
        """
        Checks to see if the current object is equal to the other object, only compares coordinates
        :param other: Different agent state
        :return: Returns true if they have the same class and have the same coordinates
        """
        return isinstance(other, AgentState) and self.position == other.position

    def __str__(self):
        """
        String representation of AgentState
        :return: Returns the attributes in the class as a string
        """
        collected = ', '.join(str(c.label) for c in self.collected_treasures) or 'None'
        triggered = ', '.join(str(t.label) for t in self.triggered_cells) or 'None'
        return (
            f"AgentState("
            f"pos={self.position.label}, "
            f"cost={self.cost:.2f}, "
            f"energy={self.energy_multiplier}, "
            f"speed={self.speed_multiplier}, "
            f"collected={{ {collected} }}, "
            f"triggered={{ {triggered} }}"
            f")"
        )


def heuristic(cell: Hexa,
              treasures: list[Hexa],
              collected: frozenset,
              energy_mul: float,
              speed_mul: float,
              rewards: list[Hexa],
              triggered: frozenset):
    """
    Heuristic to determine which treasure cell to go to
    :param cell: The current cell where the agent is at
    :param treasures: List of Hexa objects that has a treasure
    :param collected: Frozen set of collected treasures
    :param energy_mul: Current energy multiplier of the AgentState
    :param speed_mul: Current speed multiplier of the AgentState
    :param rewards: List of Hexa objects that has a reward
    :param triggered: Frozen set of triggered rewards/traps
    :return: Returns the most minimal heuristic distance with cost in mind
    """
    # Remaining treasures
    rem_t = [t for t in treasures if t not in collected]
    if not rem_t:
        return 0.0

    # Cost per step right now
    c0 = energy_mul / speed_mul

    # Direct estimate: Cost to nearest treasure
    d_t = min(hex_distance(cell, t) for t in rem_t)
    h_direct = d_t * c0

    # Via reward estimates
    h_via = []
    for r in rewards:
        if r in triggered:
            continue
        # Distance to reward
        d1 = hex_distance(cell, r)
        cost1 = d1 * c0

        # Simulate multipliers after picking up a reward
        if r.reward == 1:
            e2, s2 = 0.5, speed_mul
        elif r.reward == 2:
            e2, s2 = energy_mul, 2.0
        else:
            continue

        c1 = e2 / s2
        # From reward to nearest treasure
        d2 = min(hex_distance(r, t) for t in rem_t)
        cost2 = d2 * c1

        h_via.append(cost1 + cost2)

    # Choose the best between direct and via rewards
    return min([h_direct] + h_via)


# Reward and treasures have the same priority
# def heuristic(cell: Hexa,
#               treasures: list[Hexa],
#               collected: frozenset,
#               energy_mul: float,
#               speed_mul: float,
#               rewards: list[Hexa],
#               triggered: frozenset):
#     remaining_treasures = [t for t in treasures if t not in collected]
#     remaining_rewards = [r for r in rewards if r not in triggered]
#     goals = remaining_treasures + remaining_rewards
#
#     # If there's nothing left (no treasures or rewards), we’re done
#     if not goals:
#         return 0.0
#
#     # Cost per step under current multipliers
#     step_cost = energy_mul / speed_mul
#
#     # Straight-line hex‐distance to the closest goal (treasure or reward)
#     d_min = min(hex_distance(cell, g) for g in goals)
#
#     return d_min * step_cost


def a_star(start: Hexa, treasures, grid):
    """
    A* search to collect all treasures.
    State keeps track of:
      - position (Hexa)
      - energy_multiplier, speed_multiplier
      - collected_treasures (frozenset of Hexa)
      - triggered_cells    (frozenset of Hexa, for reward/trap)
      - path (list of Hexa), cost (float)
    :param start: Starting position of the algorithm
    :param treasures: List of treasures located on the grid
    :param grid: The grid to be traversed
    :return: Returns the state that has the most optimal path and relevant information
    """
    counter = count()
    # Initial state
    init = AgentState(position=start)
    init.collected_treasures = frozenset()
    init.triggered_cells = frozenset()
    init.cost = 0.0
    rewards = get_reward_cells(grid)
    # Priority queue of (f, tie_breaker, state)
    open_heap = []
    f0 = heuristic(start, treasures, init.collected_treasures, init.energy_multiplier, init.speed_multiplier,
                   rewards, init.triggered_cells)
    heapq.heappush(open_heap, (f0, next(counter), init))

    # Visited keys to prune: (pos_label, energy, speed, collected, triggered)
    closed = set()

    directions = ['top', 'top_right', 'bot_right', 'bot', 'bot_left', 'top_left']
    start = time.time()
    while open_heap:
        f, _, state = heapq.heappop(open_heap)
        key = (state.position.label,
               state.energy_multiplier,
               state.speed_multiplier,
               state.collected_treasures,
               state.triggered_cells)
        if key in closed:
            continue
        closed.add(key)

        # If you want to see the steps during expansion
        # print(f"Current Cell: {state.position.label}")
        # print(f"Total Cost: {state.cost}")
        # print(f"Current Speed Multiplier: {state.speed_multiplier}")
        # print(f"Current Energy Multiplier: {state.energy_multiplier}")
        # print(f"Path Taken: {[c.label for c in state.path]}\n")

        # Trap 4 is outside the loop to prevent misfire during expansion (Although there is a check already in the
        # expansion loop)
        if state.position.trap == 4 and state.position not in state.triggered_cells:
            state.collected_treasures |= set(treasures)
            for row in grid:
                for cell in row:
                    if cell.treasure:
                        cell_empty(cell)

            state.triggered_cells |= {state.position}

        # Goal test: collected all treasures
        if len(state.collected_treasures) >= len(treasures):
            return state, closed

        # Expand neighbors
        for d in directions:
            nbr = getattr(state.position, d)
            if nbr is None or nbr.trap == 4:
                continue

            new_state = state.clone()
            new_state.previous_direction = d
            new_state.position = nbr

            # Movement cost
            move_cost = 1 * (new_state.energy_multiplier / new_state.speed_multiplier)
            new_state.cost += move_cost
            new_state.path.append(nbr)

            orig = new_state.position
            event = None

            # Triggers reward/trap/treasure only once
            if nbr not in new_state.triggered_cells:
                if nbr.reward == 1:
                    new_state.energy_multiplier *= 0.5
                    event = f"Reward 1 Triggered. Energy usage halved."
                    new_state.triggered_cells |= {nbr}
                elif nbr.reward == 2:
                    new_state.speed_multiplier *= 2
                    event = f"Reward 2 Triggered. Speed doubled."
                    new_state.triggered_cells |= {nbr}

                if nbr.trap == 1:
                    new_state.energy_multiplier *= 2
                    event = f"Trap 1 Triggered. Energy usage doubled."
                    new_state.triggered_cells |= {nbr}
                elif nbr.trap == 2:
                    new_state.speed_multiplier *= 0.5
                    event = f"Trap 2 Triggered. Speed halved."
                    new_state.triggered_cells |= {nbr}
                elif nbr.trap == 3:
                    current = nbr
                    new_state.triggered_cells |= {current}

                    # If there is a trap/reward after trap 3
                    while True:
                        dest = current
                        for _ in range(2):
                            nxt = getattr(dest, new_state.previous_direction, None)
                            if not nxt:
                                break
                            dest = nxt

                        new_state.position = dest
                        new_state.path.append(dest)
                        event = f"Trap 3 Triggered. Moved from {orig.label} to {dest.label}"
                        if (dest.trap or dest.reward) and dest not in new_state.triggered_cells:
                            current = dest
                            new_state.triggered_cells |= {current}
                            if current.reward == 1:
                                new_state.energy_multiplier *= 0.5
                            elif current.reward == 2:
                                new_state.energy_multiplier *= 2

                            if current.trap == 1:
                                new_state.energy_multiplier *= 2
                            elif current.trap == 2:
                                new_state.speed_multiplier *= 0.5
                            elif current.trap == 4:
                                pass

                            if current.trap == 3:
                                continue
                        break

            # Collect treasure
            if nbr.treasure and nbr not in new_state.collected_treasures:
                event = "Treasure Collected"
                new_state.collected_treasures |= {nbr}

            new_state.path_info.append({
                'cell': new_state.position,
                'cost': new_state.cost,
                'energy': new_state.energy_multiplier,
                'speed': new_state.speed_multiplier,
                'from_dir': new_state.previous_direction,
                'event': event,
                'time_taken': time.time() - start
            })

            # Build next key to check revisit
            new_key = (new_state.position.label,
                       new_state.energy_multiplier,
                       new_state.speed_multiplier,
                       new_state.collected_treasures,
                       new_state.triggered_cells)
            if new_key in closed:
                continue

            h = heuristic(new_state.position, treasures, new_state.collected_treasures, new_state.energy_multiplier,
                          new_state.speed_multiplier, rewards, new_state.triggered_cells)
            heapq.heappush(open_heap, (new_state.cost + h, next(counter), new_state))

    # no solution
    return None


def main():
    g = setup_grip()
    start_pos = g[0][0]
    treasures = get_treasure_cells(g)
    result, closed = a_star(start_pos, treasures, g)

    if result:
        for step in result.path_info:
            cell = step['cell'].label
            cost = step['cost']
            energy = step['energy']
            speed = step['speed']
            event = step.get('event')
            path = [snap['cell'].label for snap in result.path_info[: result.path_info.index(step) + 1]]
            if event:
                print(f"Event: {event}")
            print(f"Current Cell: {cell}")
            print(f"Total Cost: {cost}")
            print(f"Current Cost per Cell: {1 * energy / speed}")
            print(f"Current Energy Multiplier: {energy}")
            print(f"Current Speed Multiplier: {speed}")
            print(f"Path Taken: {path}")
            print(f"Path Length: {len(path)}")
            print(f"Previous Direction: {step['from_dir']}")
            print(f"Time Taken Since Runtime: {step['time_taken']}\n")

        print(f"\nFound optimal path costing {result.cost:.2f}")
        print(f"Total States Expanded: {len(closed)}")
        draw_grid(g, size=2, path_data=[("Optimal A* Path", result.path)])
    else:
        print("No path found to collect all treasures.")


if __name__ == "__main__":
    main()
