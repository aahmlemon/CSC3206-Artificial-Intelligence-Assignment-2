import heapq
from itertools import count
import random
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import math
import numpy as np


class Hexa:
    def __init__(self, label=(0, 0)):
        self.label = label  # (row, col)
        self.size = 0
        self.weight = 0
        self.colour = "white"

        self.top = None
        self.top_right = None
        self.bot_right = None
        self.bot = None
        self.bot_left = None
        self.top_left = None

    def __str__(self):
        return (f"Label: {self.label}\n"
                f"Size: {self.size}\n"
                f"Weight: {self.weight}\n")

    def __repr__(self):
        return f"{self.label}"


def grid_maker(row: int, col: int):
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
    r1, q1 = a.label[0], a.label[1]
    r2, q2 = b.label[0], b.label[1]

    x1 = q1
    z1 = r1 - (q1 // 2)
    y1 = -x1 - z1

    x2 = q2
    z2 = r2 - (q2 // 2)
    y2 = -x2 - z2

    return (abs(x1 - x2) + abs(y1 - y2) + abs(z1 - z2)) // 2


# def hex_distance(start, dest):
#     """
#     Not accurate, do not use. Left for reference.
#     :param start:
#     :param dest:
#     :return:
#     """
#     if start.label[0] == dest.label[0]:
#         return abs(dest.label[1] - start.label[1])
#     elif start.label[1] == dest.label[1]:
#         return abs(dest.label[0] - start.label[0])
#     else:
#         dx = abs(dest.label[0] - start.label[0])
#         dy = abs(dest.label[1] - start.label[1])
#         if start.label[1] < dest.label[1]:
#             return dx + dy - int(math.ceil(dx / 2.0))
#         else:
#             return dx + dy - int(math.floor(dx / 2.0))


def gbfs(start: Hexa, goal: Hexa):
    open_set = []
    visited = set()
    came_from = {}
    counter = count()

    heapq.heappush(open_set, (hex_distance(start, goal), next(counter), start))
    visited.add(start)

    while open_set:
        _, _, current = heapq.heappop(open_set)

        if current == goal:
            path = []
            while current:
                path.append(current)
                current = came_from.get(current)
            return path[::-1]

        for direction in ["top", "top_right", "bot_right", "bot", "bot_left", "top_left"]:
            neighbor = getattr(current, direction)
            if neighbor and neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                heapq.heappush(open_set, (hex_distance(neighbor, goal), next(counter), neighbor))

    return None


def cell_trash(cell: Hexa, weight: int, size: int, colour: str):
    cell.weight = weight
    cell.size = size
    cell.colour = colour


def cell_empty(cell: Hexa):
    cell.weight = 0
    cell.size = 0


def get_trash_cells(grid):
    trash_cells = []
    for row in grid:
        for cell in row:
            if cell.weight > 0:
                trash_cells.append(cell)
    return trash_cells


def hex_even_q(row, col, size, total_rows):
    r_plot, q_plot = total_rows - 1 - row, col
    x = size * 3/2 * q_plot
    y = size * math.sqrt(3) * (r_plot - 0.5 * (q_plot % 2))
    return x, y


def draw_flat_hex(ax, x, y, size, facecolor='white', edgecolor='black'):
    angles = [math.radians(60 * i) for i in range(6)]
    scale = 0.9
    points = [(x + size * scale * math.cos(a), y + size * scale * math.sin(a)) for a in angles]
    points = np.array(points)
    hex_patch = patches.Polygon(points, closed=True, edgecolor=edgecolor, facecolor=facecolor)
    ax.add_patch(hex_patch)


def get_edge_point(x, y, size, angle_deg, scale=1.0):
    angle_rad = math.radians(angle_deg)
    return (x + size * scale * math.cos(angle_rad),
            y + size * scale * math.sin(angle_rad))


def draw_grid(grid, size=1, path_data=None):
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

    for row_idx, row in enumerate(grid):
        for col_idx, cell in enumerate(row):
            x, y = hex_even_q(row_idx - 1, col_idx - 1, size, total_rows)
            positions[cell] = (x, y)
            draw_flat_hex(ax, x, y, size, facecolor=cell.colour)
            ax.text(x, y, f"{cell.label}\nW:{cell.weight}\nS:{cell.size}", ha='center', va='center', fontsize=7)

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

    if path_data:
        current_color = "blue"

        for trip_type, path in path_data:
            path_coords = [positions[cell] for cell in path]
            xs, ys = zip(*path_coords)

            ax.plot(xs, ys, color=current_color, linewidth=3, marker='o', markersize=5, zorder=5)
            for i in range(len(xs) - 1):
                ax.arrow(xs[i], ys[i], xs[i+1] - xs[i], ys[i+1] - ys[i],
                         head_width=0.08 * size, head_length=0.1 * size, fc=current_color, ec=current_color,
                         length_includes_head=True, zorder=6)
            if trip_type == "disposal_trip":
                current_color = [random.random() for _ in range(3)]
    plt.axis('off')
    plt.show()


def block(row: int, col: int, grid: [[Hexa]]):
    cell = grid[row][col]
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


def clear_trash(grid, start_cell, disposal_cells, max_weight, max_size):
    current = start_cell
    current_weight = 0
    current_size = 0
    paths_taken = []
    active_trash_cells = get_trash_cells(grid)

    while active_trash_cells:
        reachable_and_collectable_trash = []
        for trash in active_trash_cells:
            if trash.weight + current_weight <= max_weight and trash.size + current_size <= max_size:
                path_to_trash = gbfs(current, trash)
                if path_to_trash:
                    reachable_and_collectable_trash.append((len(path_to_trash), trash, path_to_trash))

        if not reachable_and_collectable_trash:
            print("No more reachable trash with current capacity. Heading to disposal.")
            disposal_paths_info = []
            for d_cell in disposal_cells:
                path_to_disposal = gbfs(current, d_cell)
                if path_to_disposal:
                    disposal_paths_info.append((len(path_to_disposal), d_cell, path_to_disposal))

            if not disposal_paths_info:
                print("No path to any disposal room found. Ronny stuck.")
                break

            shortest_disposal_path_len, chosen_disposal_cell, shortest_disposal_path = min(disposal_paths_info)
            paths_taken.append(('disposal_trip', shortest_disposal_path))
            current = chosen_disposal_cell
            current_weight = 0
            current_size = 0
            print(f"Disposed trash at: {current.label}. Current capacity cleared.")
            print(f"Path Taken: {shortest_disposal_path}\n")
            # Uncomment line below if you don't want to return to starting cell after disposal
            current = start_cell
            active_trash_cells = get_trash_cells(grid)
            continue

        reachable_and_collectable_trash.sort(key=lambda x: x[0])
        shortest_path_len, target_cell, shortest_path_to_trash = reachable_and_collectable_trash[0]

        paths_taken.append(('trash_pickup', shortest_path_to_trash))
        current = target_cell
        current_weight += target_cell.weight
        current_size += target_cell.size
        print(f"Picked up trash at: {target_cell.label} (W:{target_cell.weight}, S:{target_cell.size}). Current load:"
              f" W:{current_weight}, S:{current_size}")
        print(f"Path Taken: {shortest_path_to_trash}\n")
        cell_empty(target_cell)
        active_trash_cells = get_trash_cells(grid)

    if current_weight > 0 or current_size > 0:
        print(f"All trash collected. Ronny is still carrying W:{current_weight} and S:{current_size}. "
              f"Heading to final disposal.")
        disposal_paths_info = []
        for d_cell in disposal_cells:
            path_to_disposal = gbfs(current, d_cell)
            if path_to_disposal:
                disposal_paths_info.append((len(path_to_disposal), d_cell, path_to_disposal))

        if disposal_paths_info:
            final_disposal_path_len, final_disposal_cell, final_disposal_path = min(disposal_paths_info)
            paths_taken.append(('disposal_trip', final_disposal_path))
            current = final_disposal_cell
            print(f"Final disposal successful at: {current.label}")
            print(f"Path Taken: {final_disposal_path}\n")
        else:
            print("No path to any disposal room found for final disposal.")

    return paths_taken


def main():
    purple = "#ce93d8"
    turq = "#4cb6ac"
    orange = "#ffb74c"
    blue = "#7986cb"

    g = grid_maker(6, 9)
    cell_trash(g[0][7], 30, 1, purple)
    cell_trash(g[1][3], 5, 1, orange)
    cell_trash(g[1][6], 10, 2, turq)
    cell_trash(g[1][8], 10, 3, turq)
    cell_trash(g[3][1], 30, 3, purple)
    cell_trash(g[2][2], 5, 1, orange)
    cell_trash(g[2][4], 10, 2, turq)
    cell_trash(g[3][7], 20, 2, blue)
    cell_trash(g[4][3], 5, 3, orange)
    cell_trash(g[4][4], 20, 1, blue)
    cell_trash(g[4][6], 5, 2, orange)
    cell_trash(g[5][0], 10, 1, turq)

    disposal_cells = [g[5][2], g[5][8], g[0][5]]
    start_cell = g[0][0]
    total_steps = 0
    total_disposals = 0

    paths = clear_trash(g, start_cell, disposal_cells, max_weight=40, max_size=5)
    for i in paths:
        total_steps += len(i[1]) - 1
        if i[0] == "disposal_trip":
            total_disposals += 1
    print(f"Total Steps Taken: {total_steps}\nTotal Trips to Disposal Room: {total_disposals}")
    draw_grid(g, size=2, path_data=paths)


if __name__ == "__main__":
    main()
