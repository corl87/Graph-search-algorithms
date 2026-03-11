import random
import heapq
import json
import ast
import time
from collections import deque
import matplotlib.pyplot as plt
import numpy as np
from tests import run_validation_tests

# --- 1. SEARCH ALGORITHMS ---

def run_bfs(start, goal, m, n, edge_costs):
    start_time = time.perf_counter()
    frontier = deque([(start, [start], 0)])
    explored = set()
    expanded = 0
    generated = 1
    max_frontier = 1
    
    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        curr, path, cost = frontier.popleft()
        
        if curr == goal:
            return _build_res(path, cost, expanded, generated, max_frontier, start_time, "success")
        
        if curr not in explored:
            explored.add(curr)
            expanded += 1
            for nxt in get_neighbors(curr, m, n):
                if nxt not in explored:
                    frontier.append((nxt, path + [nxt], cost + edge_costs[(curr, nxt)]))
                    generated += 1
                    
    return _build_res([], 0, expanded, generated, max_frontier, start_time, "failure")

def run_dfs(start, goal, m, n, edge_costs):
    start_time = time.perf_counter()
    frontier = [(start, [start], 0)]
    explored = set()
    expanded = 0
    generated = 1
    max_frontier = 1
    
    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        curr, path, cost = frontier.pop()
        
        if curr == goal:
            return _build_res(path, cost, expanded, generated, max_frontier, start_time, "success")
        
        if curr not in explored:
            explored.add(curr)
            expanded += 1
            for nxt in get_neighbors(curr, m, n):
                if nxt not in explored:
                    frontier.append((nxt, path + [nxt], cost + edge_costs[(curr, nxt)]))
                    generated += 1
                    
    return _build_res([], 0, expanded, generated, max_frontier, start_time, "failure")

def run_ucs(start, goal, m, n, edge_costs):
    start_time = time.perf_counter()
    frontier = [(0, start, [start])] # (cost, state, path)
    explored = set()
    expanded = 0
    generated = 1
    max_frontier = 1
    
    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        cost, curr, path = heapq.heappop(frontier)
        
        if curr == goal:
            return _build_res(path, cost, expanded, generated, max_frontier, start_time, "success")
        
        if curr not in explored:
            explored.add(curr)
            expanded += 1
            for nxt in get_neighbors(curr, m, n):
                if nxt not in explored:
                    move_cost = edge_costs[(curr, nxt)]
                    heapq.heappush(frontier, (cost + move_cost, nxt, path + [nxt]))
                    generated += 1
                    
    return _build_res([], 0, expanded, generated, max_frontier, start_time, "failure")

# --- 2. UTILITIES ---

def _build_res(path, cost, expanded, generated, max_f, start_t, status):
    runtime_ms = (time.perf_counter() - start_t) * 1000
    return {
        "status": status,
        "path": path,
        "steps": len(path) - 1 if path else 0,
        "total_cost": int(cost),
        "expanded_states": expanded,
        "generated_nodes": generated,
        "max_frontier_size": max_f,
        "runtime_ms": round(runtime_ms, 6)
    }

def get_neighbors(curr, m, n):
    r, c = curr
    res = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < m and 0 <= nc < n: res.append((nr, nc))
    return res

def parse_config(filename):
    config = {}
    with open(filename, 'r') as f:
        for line in f:
            if '=' in line and not line.strip().startswith('//'):
                key, val = line.split('=')
                key = key.strip().lower().replace(" ", "_")
                val = val.strip()
                try:
                    config[key] = ast.literal_eval(val)
                except (ValueError, SyntaxError):
                    config[key] = val
    return config

def plot_single_result(m, n, start, goal, weights, info, algo_name):
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(weights, cmap='YlGnBu', origin='upper', alpha=0.5)
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Average Edge Cost', rotation=270, labelpad=15)
    
    ax.set_xticks(np.arange(-.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-.5, m, 1), minor=True)
    ax.grid(which='minor', color='gray', linestyle='-', linewidth=0.5)

    # Plot Start (Blue) and Goal (Red)
    ax.text(start[1], start[0], 'S', ha='center', va='center', color='blue', weight='bold', fontsize=15)
    ax.text(goal[1], goal[0], 'G', ha='center', va='center', color='red', weight='bold', fontsize=15)

    if info["path"]:
        rows, cols = zip(*info["path"])
        ax.plot(cols, rows, color='darkgreen', marker='o', linewidth=3, markersize=6, alpha=0.9)
    
    ax.set_title(f"{algo_name.upper()} SEARCH\nCost: {info['total_cost']} | Expanded: {info['expanded_states']}", fontsize=14)
    ax.set_xticks([]); ax.set_yticks([])
    plt.show()

# --- 3. MAIN ---

def main():
    try:
        cfg = parse_config('config.txt')
        random.seed(cfg['seed'])
        m, n = cfg['grid_width'], cfg['grid_length']
        
        edge_costs = {}
        cell_weights = np.zeros((m, n))
        for r in range(m):
            for c in range(n):
                out_costs = []
                for nxt in get_neighbors((r, c), m, n):
                    cost = random.randint(cfg['min_cost'], cfg['max_cost'])
                    edge_costs[((r, c), nxt)] = cost
                    out_costs.append(cost)
                cell_weights[r, c] = sum(out_costs) / len(out_costs) if out_costs else 0

        dispatch = {'bfs': run_bfs, 'dfs': run_dfs, 'ucs': run_ucs}
        selected = cfg['algorithm'].lower()
        
        if selected in dispatch:
            result_data = dispatch[selected](cfg['start'], cfg['goal'], m, n, edge_costs)
            
            # Final JSON structure merging meta and results
            output = {
                "algorithm": selected,
                "m": m, "n": n,
                "start": cfg['start'], "goal": cfg['goal'],
                "min_cost": cfg['min_cost'], "max_cost": cfg['max_cost'],
                "seed": cfg['seed'],
                **result_data
            }
            
            with open("results.json", "w") as f:
                json.dump(output, f, indent=4)
                
            print(f"Done. Runtime: {output['runtime_ms']} ms. Status: {output['status']}")
            plot_single_result(m, n, cfg['start'], cfg['goal'], cell_weights, output, selected)
        else:
            print(f"Error: Algorithm '{selected}' not found in dispatcher.")
            
        run_validation_tests(m, n, cfg['start'], cfg['goal'], edge_costs, output)
            
        
            
    except FileNotFoundError:
        print("Error: config.txt not found in directory.")

if __name__ == "__main__":
    main()
