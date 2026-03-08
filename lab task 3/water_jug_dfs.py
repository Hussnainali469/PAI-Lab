"""
Water Jug Problem using Depth-First Search (DFS)
Problem: You have two jugs with capacities of 4 gallons and 3 gallons.
Goal: Measure exactly 2 gallons of water.
"""

def water_jug_dfs(jug1_capacity, jug2_capacity, target):
    """
    Solve the Water Jug Problem using Depth-First Search.
    
    Parameters:
    - jug1_capacity: Maximum capacity of jug 1
    - jug2_capacity: Maximum capacity of jug 2
    - target: Target amount of water to measure
    
    Returns:
    - List of states and rules applied to reach the goal
    """
    
    # Initial state: both jugs are empty
    initial_state = (0, 0)
    
    # Stack for DFS: stores (current_state, path, rules_applied)
    stack = [(initial_state, [initial_state], [])]
    
    # Set to keep track of visited states
    visited = set()
    visited.add(initial_state)
    
    def get_possible_moves(state):
        """
        Generate all possible moves from the current state.
        Returns list of (new_state, rule_description)
        """
        jug1, jug2 = state
        moves = []
        
        # Rule 1: Fill Jug 1 completely
        if jug1 < jug1_capacity:
            moves.append(((jug1_capacity, jug2), "Rule 1: Fill Jug 1 (4-gallon)"))
        
        # Rule 2: Fill Jug 2 completely
        if jug2 < jug2_capacity:
            moves.append(((jug1, jug2_capacity), "Rule 2: Fill Jug 2 (3-gallon)"))
        
        # Rule 3: Empty Jug 1
        if jug1 > 0:
            moves.append(((0, jug2), "Rule 3: Empty Jug 1"))
        
        # Rule 4: Empty Jug 2
        if jug2 > 0:
            moves.append(((jug1, 0), "Rule 4: Empty Jug 2"))
        
        # Rule 5: Pour water from Jug 1 to Jug 2
        if jug1 > 0 and jug2 < jug2_capacity:
            pour_amount = min(jug1, jug2_capacity - jug2)
            new_jug1 = jug1 - pour_amount
            new_jug2 = jug2 + pour_amount
            moves.append(((new_jug1, new_jug2), f"Rule 5: Pour Jug 1 -> Jug 2 (pour {pour_amount} gallons)"))
        
        # Rule 6: Pour water from Jug 2 to Jug 1
        if jug2 > 0 and jug1 < jug1_capacity:
            pour_amount = min(jug2, jug1_capacity - jug1)
            new_jug1 = jug1 + pour_amount
            new_jug2 = jug2 - pour_amount
            moves.append(((new_jug1, new_jug2), f"Rule 6: Pour Jug 2 -> Jug 1 (pour {pour_amount} gallons)"))
        
        return moves
    
    # DFS Search
    while stack:
        current_state, path, rules = stack.pop()
        jug1, jug2 = current_state
        
        # Check if goal is reached
        if jug1 == target or jug2 == target:
            return path, rules
        
        # Explore all possible moves
        for new_state, rule in get_possible_moves(current_state):
            if new_state not in visited:
                visited.add(new_state)
                stack.append((new_state, path + [new_state], rules + [rule]))
    
    return None, None  # No solution found


def print_solution(path, rules):
    """Print the solution with states and rules applied at each step."""
    print("=" * 60)
    print("WATER JUG PROBLEM - SOLUTION USING DFS")
    print("=" * 60)
    print(f"\nJug 1 Capacity: 4 gallons")
    print(f"Jug 2 Capacity: 3 gallons")
    print(f"Target: 2 gallons")
    print("\n" + "-" * 60)
    print("RULES AVAILABLE:")
    print("-" * 60)
    print("Rule 1: Fill Jug 1 completely")
    print("Rule 2: Fill Jug 2 completely")
    print("Rule 3: Empty Jug 1")
    print("Rule 4: Empty Jug 2")
    print("Rule 5: Pour water from Jug 1 to Jug 2")
    print("Rule 6: Pour water from Jug 2 to Jug 1")
    print("-" * 60)
    
    print("\nSOLUTION STEPS:")
    print("-" * 60)
    
    print(f"\nStep 0: Initial State")
    print(f"   State: Jug1 = {path[0][0]} gallons, Jug2 = {path[0][1]} gallons")
    
    for i, (state, rule) in enumerate(zip(path[1:], rules), 1):
        print(f"\nStep {i}: {rule}")
        print(f"   State: Jug1 = {state[0]} gallons, Jug2 = {state[1]} gallons")
    
    print("\n" + "=" * 60)
    print("GOAL REACHED!")
    final_state = path[-1]
    if final_state[0] == 2:
        print(f"Jug 1 contains exactly 2 gallons of water.")
    else:
        print(f"Jug 2 contains exactly 2 gallons of water.")
    print("=" * 60)


def main():
    # Define the problem parameters
    jug1_capacity = 4  # 4-gallon jug
    jug2_capacity = 3  # 3-gallon jug
    target = 2         # Goal: measure 2 gallons
    
    # Solve using DFS
    path, rules = water_jug_dfs(jug1_capacity, jug2_capacity, target)
    
    if path:
        print_solution(path, rules)
    else:
        print("No solution found!")


if __name__ == "__main__":
    main()
