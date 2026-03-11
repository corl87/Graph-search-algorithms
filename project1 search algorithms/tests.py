
def run_validation_tests(m, n, start, goal, edge_costs, result_json):
    path = result_json.get("path", [])
    total_cost_reported = result_json.get("total_cost", 0)
    status = result_json.get("status", "failure")

    print("\n--- Running Validation Tests ---")

    if status != "success" or not path:
        print("Result status is 'failure'. Skipping path validation.")
        return

    # Test 1: Start and End Points
    start_node = list(path[0])
    end_node = list(path[-1])
    expected_start = list(start)
    expected_goal = list(goal)

    test_1 = (start_node == expected_start and end_node == expected_goal)
    print("Test 1 (Start at S, End at G): " + str(test_1))

    # Test 2: Legal Moves and Bounds
    legal_moves = True
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i+1]
        
        if not (0 <= r2 < m and 0 <= c2 < n):
            legal_moves = False
            break
            
        dist = abs(r1 - r2) + abs(c1 - c2)
        if dist != 1:
            legal_moves = False
            break

    print("Test 2 (Legal moves & In-Bounds): " + str(legal_moves))

    # Test 3: UCS Cost Verification
    recomputed_cost = 0
    for i in range(len(path) - 1):
        u = tuple(path[i])
        v = tuple(path[i+1])
        recomputed_cost += edge_costs.get((u, v), 0)

    test_3 = (recomputed_cost == total_cost_reported)
    print("Test 3 (Path Cost Verification): " + str(test_3))
    if not test_3:
        print(f"   - Recomputed: {recomputed_cost} vs Reported: {total_cost_reported}")

    # Test 4: Path Continuity (Cycle Detection)
    # Convert list of lists to list of tuples for hashing
    tuple_path = [tuple(state) for state in path]
    unique_states = set(tuple_path)
    
    # A graph-search path should have no duplicate states
    test_4 = (len(unique_states) == len(tuple_path))
    print("Test 4 (Path Continuity/No Cycles): " + str(test_4))
    
    if not test_4:
        # Identify the duplicate for the user
        seen = set()
        dupes = [x for x in tuple_path if x in seen or seen.add(x)]
        print(f"   - Cycle detected at states: {dupes}")

    print("--------------------------------\n")
