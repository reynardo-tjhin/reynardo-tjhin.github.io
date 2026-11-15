from collections import deque


def find_augmenting_path(adjacency_list: dict[int, list[int]], start_left_vertex: int, matches: dict[int, int]) -> list[int]:
    queue: deque[int] = deque([start_left_vertex])
    
    # define the visited sets (split into two)
    visited_left: set[int] = {start_left_vertex}
    visited_right: set[int] = set()
    
    parent: dict[int, int] = {}

    # perform bfs traversal
    while (queue):
        current_left_vertex: int = queue.popleft()
        for u in adjacency_list.get(current_left_vertex, []):

            # u is confirmed to be ALWAYS the right vertex
            # case 1: already visited
            if (u in visited_right): continue
            
            # visit the right vertex
            visited_right.add(u)
            parent[u] = current_left_vertex
            
            # case 2: right vertex u is not in matching set
            if (matches.get(u) is None):
                
                # found the augmenting path
                augmenting_path: list[int] = []
                cur_node: int | None = u
                while (cur_node is not None):
                    augmenting_path.append(cur_node)
                    cur_node = parent.get(cur_node)

                return augmenting_path

            # case 3: right vertex u is in the matching set (matched with the left vertex w)
            # w is the left vertex
            w: int | None = matches.get(u)
            if (w not in visited_left and w is not None):
                queue.append(w)
                parent[w] = u
                visited_left.add(w)
    
    return []


def kuhn_algorithm(adjacency_list: dict[int, list[int]], left_vertices: list[int]) -> list[tuple[int, int]]:
    
    # key: right vertex
    # value: left vertex
    matches: dict[int, int] = {}

    # iterate the left vertices    
    for u in left_vertices:
        if (u in matches.values()): continue
                
        # find augmenting path
        augmenting_path: list[int] = find_augmenting_path(adjacency_list, u, matches)
        
        # augmenting path ALWAYS starts from unmatched right vertex
        # augmenting path ALWAYS has an even length
        assert len(augmenting_path) % 2 == 0
        
        # flip the vertices in the augmenting path
        i: int = 0
        while (i < len(augmenting_path)):
            
            right_vertex: int = augmenting_path[i]
            left_vertex: int = augmenting_path[i + 1]
            
            matches[right_vertex] = left_vertex
            i += 2
    
    # rebuild matches
    output: list[tuple[int, int]] = []
    for key, value in matches.items():
        output.append((value, key))
    
    return output


def _add_edge(adjacency_list: dict[int, list[int]], u: int, v: int) -> None:
    adjacency_list[u].append(v)
    adjacency_list[v].append(u)


def main():
    # define the examples
    examples = [
        ( # example 1
            10, # number of vertices
            [ # edge list
                (0,7), (0,8), (1,6), (1,7), (2,6), (2,7), 
                (3,5), (3,6), (3,8), (3,9), (4,5), (4,9)
            ],
            [0, 1, 2, 3, 4], # left vertices
        )
    ]
    
    # iterate each example
    for example in examples:
        
        # properties of graph
        V: int = example[0]
        edge_list: list[tuple[int, int]] = example[1]
        
        # already assume a bipartite graph
        left_vertices: list[int] = example[2]
        
        # build the adjacency list
        adjacency_list: dict[int, list[int]] = {i: [] for i in range(V)}
        
        # populate the edges
        for u, v in edge_list:
            _add_edge(adjacency_list, u, v)
        
        # run the Kuhn's algorithm
        print(kuhn_algorithm(
            adjacency_list=adjacency_list,
            left_vertices=left_vertices,
        ))


if (__name__ == "__main__"):
    main()