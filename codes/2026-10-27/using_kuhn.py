from collections import deque


def find_augmenting_path(adjacency_list: dict[int, list[int]], start_left_vertex: int, matches: dict[int, int]) -> list[int]:
    # matches:
    # key: right vertex
    # value: left vertex
    
    # define the important variables for finding augmenting path
    queue: deque[int] = deque([start_left_vertex])
    visited_left: set[int] = {start_left_vertex}
    visited_right: set[int] = set()
    parent: dict[int, int] = {}
    
    # BFS traversal
    while (queue):
        current_left_node: int = queue.popleft()
        for v in adjacency_list.get(current_left_node, []):
            # v is the right vertex
            # case 1: v has been visited before
            if (v in visited_right): continue
            
            # visit v
            visited_right.add(v)
            parent[v] = current_left_node
            
            # case 2: v is not in matching
            if (matches.get(v) is None):
                                
                # found the augmenting path
                cur_node: int | None = v
                augmenting_path: list[int] = []
                while (cur_node != None):
                    augmenting_path.append(cur_node)
                    cur_node = parent.get(cur_node, None)
                
                return augmenting_path
            
            # case 3: v is in matching set and v is matched with left vertex w
            w: int = matches.get(v)
            if (w not in visited_left):
                queue.append(w)
                visited_left.add(w)
                parent[w] = v
    
    return []
            


def using_kuhn(n: int, marked_by: list[int | None]) -> list[int] | None:
    
    # left vertices: markers
    # right vertices: being marked
    # edge: denotes left vertex marking right vertex
    
    # special case: n = 1; allow self-mark
    if (n == 1):
        return [1]
    
    # the marker ids that are already taken by a preset
    used: set[int] = {marker for marker in marked_by if marker is not None}

    # build the edge list
    edge_list: list[tuple[int, int]] = []
    for i in range(1, n + 1): # the marker
        # condition 1: already marking
        if (i in used):
            continue

        for j in range(1, n + 1): # the one being marked
            # condition 2: cannot self-mark
            if (i == j):
                continue
            
            # condition 3: already being marked
            if (marked_by[j - 1] is not None):
                continue
            
            # add the edge
            edge_list.append((i,j+n))
    
    # build the adjacency list
    adjacency_list: dict[int, list[int]] = {(i + 1): [] for i in range(n*2)}
    
    # only left -> right; going back right -> left uses the matches dict
    for u, v in edge_list:
        adjacency_list[u].append(v)
    
    # define the matches
    # key: right vertex (being marked)
    # value: left vertex (marker)
    matches: dict[int, int] = {}
    
    left_vertices: list[int] = [i for i in range(1, n + 1)]
    for u in left_vertices:
        # u is already matched
        if (u in matches.values()): continue
        
        # find the augmenting path
        augmenting_path: list[int] = find_augmenting_path(adjacency_list, u, matches)

        # flip the edge
        # augmenting path goes from right to left
        i: int = 0
        while (i < len(augmenting_path)):
            left_vertex: int = augmenting_path[i + 1]
            right_vertex: int = augmenting_path[i]
            matches[right_vertex] = left_vertex
            i += 2
    
    # for the already assigned marker
    for i, marker in enumerate(marked_by):
        if (marker != None):
            matches[i + 1 + n] = marker
        
    # build the result and return
    result: list[int] = []
    for i in range(1, n + 1):
        if (matches.get(i + n) is None): return None
        result.append(matches[i + n])
    
    return result

if (__name__ == "__main__"):
    
    # Sample Example (to test)
    n: int = 4
    marked_by: list[int | None] = [3, None, None, None]
    print(using_kuhn(n, marked_by))
    
    # Example 1
    n: int = 1
    marked_by: list[int | None] = [None]
    assert using_kuhn(n, marked_by) == [1]
    
    # Example 2
    n: int = 2
    marked_by: list[int | None] = [None, None]
    assert using_kuhn(n, marked_by) == [2, 1]
    
    # Example 3
    n: int = 4
    marked_by: list[int | None] = [3, None, None, None]
    actual_output: list[int] | None = using_kuhn(n, marked_by)
    assert (
        actual_output == [3, 1, 4, 2] or
        actual_output == [3, 4, 1, 2] or
        actual_output == [3, 4, 2, 1]
    )

    # Example 4
    n: int = 3
    marked_by: list[int | None] = [2, 1, None]
    assert (using_kuhn(n, marked_by) == None)
    
    # Example 5
    n: int = 3
    marked_by: list[int | None] = [None, None, None]
    actual_output: list[int] | None = using_kuhn(n, marked_by)
    assert (
        actual_output == [2, 3, 1] or
        actual_output == [3, 1, 2]
    )
    
    # Example 6
    n: int = 2
    marked_by: list[int | None] = [2, None]
    assert using_kuhn(n, marked_by) == [2, 1]
    
    # Example 7
    n: int = 3
    marked_by: list[int | None] = [2, None, 1]
    assert using_kuhn(n, marked_by) == [2, 3, 1]
    
    # Example 8
    n: int = 5
    marked_by: list[int | None] = [2, 3, None, None, 1]
    assert using_kuhn(n, marked_by) == [2, 3, 4, 5, 1]
    