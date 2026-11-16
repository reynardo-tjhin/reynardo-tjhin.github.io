def assign_markers(n: int, marked_by: list[int | None]) -> list[int] | None:
    
    # single player
    if (n == 1):
        return [1]
    
    # not marked
    A: list[int] = [i + 1 for i in range(n) if marked_by[i] is None]
    
    # get the players that are not available
    used: set[int] = {marker for marker in marked_by if marker is not None}
    
    # available markers
    B: list[int] = [i + 1 for i in range(n) if (i + 1 not in used)]
    
    # each participant is already marked
    if (len(A) == 0):
        return list(marked_by)
    
    # only one participant is not marked
    if (len(A) == 1): # B's length is also 1 (according to the constraint)
        
        if (A[0] == B[0]): # Example 4
            return None
        
        # assign the one participant that is not marked
        result: list[int] = []
        for i in range(n):
            if (marked_by[i] is not None):
                result.append(marked_by[i])
            else:
                result.append(B[0])
                
        return result
    
    assign_markers_on_unassigned: list[int] = []
    for i, _ in enumerate(A):
        assign_markers_on_unassigned.append(B[(i + 1) % len(B)])
        
    # check if collide
    for i, not_marked in enumerate(A):
        # swap
        if (assign_markers_on_unassigned[i] == not_marked):            
            j: int = (i + 1) % len(assign_markers_on_unassigned)
            temp: int = assign_markers_on_unassigned[i]
            assign_markers_on_unassigned[i] = assign_markers_on_unassigned[j]
            assign_markers_on_unassigned[j] = temp
    
    # build the result
    result: list[int] = list(marked_by)
    ind: int = 0
    for i in range(n):
        if (result[i] is None):
            result[i] = assign_markers_on_unassigned[ind]
            ind += 1
    
    return result
    
    
if (__name__ == "__main__"):
    
    # Example 1
    n: int = 1
    marked_by: list[int | None] = [None]
    assert assign_markers(n, marked_by) == [1]
    
    # Example 2
    n: int = 2
    marked_by: list[int | None] = [None, None]
    assert assign_markers(n, marked_by) == [2, 1]
    
    # Example 3
    n: int = 4
    marked_by: list[int | None] = [3, None, None, None]
    actual_output: list[int] | None = assign_markers(n, marked_by)
    assert (
        actual_output == [3, 1, 4, 2] or
        actual_output == [3, 4, 1, 2] or
        actual_output == [3, 4, 2, 1]
    )

    # Example 4
    n: int = 3
    marked_by: list[int | None] = [2, 1, None]
    assert (assign_markers(n, marked_by) == None)
    
    # Example 5
    n: int = 3
    marked_by: list[int | None] = [None, None, None]
    actual_output: list[int] | None = assign_markers(n, marked_by)
    assert (
        actual_output == [2, 1, 3] or
        actual_output == [3, 1, 2] or
        actual_output == [2, 3, 1]
    )
    
    # Example 6
    n: int = 2
    marked_by: list[int | None] = [2, None]
    assert assign_markers(n, marked_by) == [2, 1]
    
    # Example 7
    n: int = 3
    marked_by: list[int | None] = [2, None, 1]
    assert assign_markers(n, marked_by) == [2, 3, 1]
    
    # Example 8
    n: int = 5
    marked_by: list[int | None] = [2, 3, None, None, 1]
    assert assign_markers(n, marked_by) == [2, 3, 4, 5, 1]
    