from collections import deque


def find_augmenting_path(adjacency_list: dict[int, list[int]], start_left_vertex: int, matches: dict[int, int]) -> list[int]:
    """
    Find an augmenting path in a bipartite graph, starting from a free left vertex.

    What is an augmenting path?
    ---------------------------
    A path that:
        1. starts at an unmatched vertex and ends at an unmatched vertex, and
        2. alternates between edges NOT in the matching and edges IN the matching.

    If one exists, flipping every edge along it (unmatched <-> matched) grows the
    matching by exactly one edge. If none exists from any free left vertex, the
    current matching is already maximum.

    Why is this easy in a bipartite graph?
    --------------------------------------
    - (Definition of bipartite graph) The graph has a left side L and a right side R, 
        and every edge goes L <-> R. So from a left vertex we always step to a right 
        vertex, and vice versa.
    - An augmenting path that starts on the left must therefore end on the right.
    - A right vertex has exactly ONE matched edge (the one binding it to its
        matched left partner). So once we step into a right vertex, the only way
        forward along an alternating path is that matched edge, which leads to a
        single left vertex.
    - Conclusion: we only need to *expand* left vertices; right vertices are
        either a dead end (already visited) or a stepping stone via their match.

    Search strategy (BFS over left vertices)
    ----------------------------------------
    For each right neighbour `u` of the current left vertex `v`:
        case 1. `u` already visited        -> skip it.
        case 2. `u` unmatched              -> `u` is the free right end of the
                                            path; walk back through `parent`
                                            and return the path.
        case 3. `u` matched to left `w`    -> `w` is the only continuation;
                                            enqueue it if not yet visited.

    Returns
    -------
    The augmenting path as a list of vertex ids, ordered from the free RIGHT
    vertex back to `start_left_vertex` (reverse of traversal order). Returns
    an empty list if no augmenting path exists from `start_left_vertex`.
    """
    # Precondition: the start vertex must be unmatched, otherwise it cannot be
    # the head of an augmenting path. `matches` stores matched LEFT vertices as
    # values, so "not present in matches" == "not currently matched".
    assert start_left_vertex not in matches.values()
    
    # BFS frontier: left vertices whose neighbours we still need to inspect.
    queue: deque[int] = deque([start_left_vertex])
    
    # `parent[x]` = the vertex we arrived at `x` from along the alternating path.
    # Used to reconstruct the path once we hit a free right vertex.
    parent: dict[int, int] = {}
    
    # Two separate visited sets: one for each side of the graph.
    # Kept apart so it's obvious which side a vertex belongs to and so we
    # never enqueue the same left vertex twice.
    visited_left: set[int] = {start_left_vertex}
    visited_right: set[int] = set()
    
    # We only pop LEFT vertices; alternation to the right side is implicit.
    while (queue):
        v: int = queue.popleft()
        
        # `v` is a left vertex, so every neighbour `u` is a right vertex.
        for u in adjacency_list.get(v):
            
            # u is the right vertex
            # case 1: this right vertex was already reached by a shorter path.
            if u in visited_right: continue
            
            # Mark as visited and remember how we got here.
            visited_right.add(u)
            parent[u] = v
            
            # case 2: `u` is unmatched -> we reached the far end of an
            # augmenting path. Reconstruct it by walking `parent` backwards.
            if matches.get(u) is None:
                # found augmenting path ending at u
                # augment along parent pointers from u back to start_left_vertex
                augmenting_path: list[int] = []
                
                # from right to left
                current_node: int | None = u
                while (current_node is not None):
                    augmenting_path.append(current_node)
                    current_node = parent.get(current_node)
                
                return augmenting_path
            
            # Case 3: `u` is matched to left vertex `w`. The matched edge
            # u--w is the only forward step; continue the search from `w`.
            w: int = matches.get(u)
            if (w not in visited_left):
                visited_left.add(w)
                parent[w] = u
                queue.append(w)
    
    # Exhausted the reachable left vertices without hitting a free right
    # vertex -> no augmenting path exists from `start_left_vertex`.
    return []


def main():
    
    # define the examples
    examples = [
        ( # example 1
            10, # number of vertices
            [ # edge list
                (0,7), (0,8), (1,6), (1,7), (2,6), (2,7), 
                (3,5), (3,6), (3,8), (3,9), (4,5), (4,9)
            ],
            # left vertices:  [0, 1, 2, 3, 4]
            # right vertices: [5, 6, 7, 8, 9]
            # key: right vertex
            # value: left vertex
            {5: 3, 6: 1, 7: 0, 9: 4}
        )
    ]
    
    # define the add edge function
    def add_edge(adjacency_list: dict[int, list[int]], u: int, v: int) -> None:
        adjacency_list[u].append(v)
        adjacency_list[v].append(u)
    
    # build the adjacency list graph
    for example in examples:
        
        # get the number of vertices, edge list and matches
        V: int = example[0]
        edge_list: list[tuple[int, int]] = example[1]
        matches: list[int] = example[2]
        
        # define the adjacency list
        adjacency_list: dict[int, list[int]] = {i: [] for i in range(V)}
        
        # add edges to the adjacency list
        for u,v in edge_list:
            add_edge(adjacency_list, u, v)
        
        print(find_augmenting_path(
            adjacency_list=adjacency_list,
            start_left_vertex=2,
            matches=matches,
        ))
        

if (__name__ == "__main__"):
    main()