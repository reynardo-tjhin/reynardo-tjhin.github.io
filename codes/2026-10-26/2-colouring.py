from collections import deque


def two_colour(adjacency_list: dict[int, list[int]]) -> bool:
    
    # initialise the variables
    colour: dict[int, int] = {}
    
    for start in adjacency_list:
        
        if (start in colour):
            continue
        
        # define the variables for BFS graph traversal
        colour[start] = 0
        queue: deque[int] = deque([start])
        current_node: int = start
        
        # iteratively traverse the graph
        while (len(queue) != 0):
            current_node = queue.popleft()
            for v in adjacency_list.get(current_node, []):
                if (v not in colour):
                    colour[v] = 1 - colour[current_node]
                    queue.append(v)
                elif (colour[v] == colour[current_node]):
                    return False
    
    return True
        

def main():
    
    # define the examples
    examples: list[tuple[int, list[tuple[int, int]]]] = [
        (
            # example 1: bipartite graph
            5, [(0, 1), (1, 2), (2, 3), (3, 0), (2, 4)],
        ),
        (
            # example 2: non-bipartite graph (triangle)
            3, [(0, 1), (1, 2), (2, 0)],
        )
    ]
    for V, edge_list in examples:
    
        # define the adjacency list
        adjacency_list: dict[int, list[int]] = {i: [] for i in range(V)}
        
        # define the function to add edge to the graph
        def add_edge(adjacency_list: dict[int, list[int]], u: int, v: int):
            adjacency_list[u].append(v)
            adjacency_list[v].append(u)
        
        # add the edge to the adjacency list
        for u, v in edge_list:
            add_edge(adjacency_list, u, v)
        
        # print the answer
        print(two_colour(adjacency_list))

if (__name__ == "__main__"):
    main()
