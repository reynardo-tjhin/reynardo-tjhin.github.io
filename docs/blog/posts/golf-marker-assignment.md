---
title: Golf Marker Assignment
slug: golf-marker-assignment
date: 2026-11-01
categories:
- Data Structures and Algorithms
description: Assigning Golf Markers to the Golf Players
comments: true
---

# Golf Marker Assignment

While developing my personal project, I needed to create a feature to assign markers to each participant. This sounds like a Leetcode problem. Hence, I'm blogging the problem and its solution here.

<!-- more -->

## Problem Statement

You are given an integer `n` and an array `marked_by` of length `n`, where `marked_by[i]` is the id of the player assigned to mark the player with id `i + 1` (players are numbered `1` to `n`), or `None` if no marker is assigned yet. Entries that are not `None` are called presets and are kept unchanged.

Here are the requirements:

* A golf player can only be marked by another golf player, i.e. every marker is one of the `n` participants.
* A golf player cannot be marked by themself, i.e. no self-mark, except when `n = 1`.
* Each golf player marks at most one player.

Return a new complete marked_by array. marked_by must not be modified. Return None if not possible.

## Examples

### Example 1

**Input:** `n = 1, marked_by = [None]`

**Output:** `[1]`

**Explanation:**

There's only a single participant. The participant is the marker.

### Example 2

**Input:** `n = 2, marked_by = [None, None]`

**Output:** `[2, 1]`

**Explanation:**

There are two participants. Each participant has no marker, therefore, each participant is assigned the other participant as the marker.

### Example 3

**Input:** `n = 4, marked_by = [3, None, None, None]`

**Output:** `[3, 1, 4, 2]` or `[3, 4, 1, 2]` or `[3, 4, 2, 1]`

**Explanation:**

Player 1 is already marked by player 3. The other players need to be assigned. However, no self-mark is allowed.

### Example 4

**Input:** `n = 3, marked_by = [2, 1, None]`

**Output:** `None`

**Explanation:**

There is no valid marker for the player with id 3: players 1 and 2 are already marking others, leaving player 3 as the only unused marker, which would be a self-mark.

## Constraints

* `1 <= n <= 100`
* `marked_by.length == n`
* `marked_by[i]` is either `None` or an integer from `1` to `n`.
* Preset markers are guaranteed valid: no preset is a self-mark (except when `n = 1`), and no id appears as a preset marker more than once.
* There can be more than one answer. Any valid completion is accepted.

## Solution

### First Instinct

The first instinct is greedy: collect the players that still need a marker, collect the ids that are not used as a marker yet, and pair them up.

* `A` — the unmarked players, i.e. every `i + 1` where `marked_by[i]` is `None`
* `B` — the available markers, i.e. every id that does not appear in `marked_by`

Both lists always have the same length, because every preset marker fills exactly one slot of `A` and consumes exactly one id from `B`. Pairing them index by index would hand every player their own id, so shift `B` by one instead.

For example

```py
n: int = 4
marked_by: list[int | None] = [None, None, None, None]
```

here `A = [1, 2, 3, 4]` and `B = [1, 2, 3, 4]`

* player 1 will be marked by player 2
* player 2 will be marked by player 3
* player 3 will be marked by player 4
* player 4 will be marked by player 1

everyone is marked, nobody marks themself, and it only costs one shift. Below is a snippet of the code.

```py
# greedily assign markers on unassigned
assign_markers_on_unassigned: list[int] = []
for i, _ in enumerate(A):
    assign_markers_on_unassigned.append(B[(i + 1) % len(B)])
```

However, the same shift can still land a player on their own id.

```py
n: int = 4
marked_by: list[int | None] = [3, None, None, None]
```

* the unmarked players are `A = [2, 3, 4]`
* the available markers are `B = [1, 2, 4]`
* shifting `B` by one gives `[2, 4, 1]`
* player 2 is marked by player 2
* player 3 is marked by player 4
* player 4 is marked by player 1

the first pairing is a self-mark. The preset pushed the two lists out of phase, so the shift that was safe on its own is no longer safe.

### Second Instinct

The first instinct only ever fails by producing a self-mark, so the real question is whether an ordering that avoids every self-mark exists at all.

There are two groups. One group is the markers, the players who do the marking. The other group is the players being marked. Both groups contain the same `n` people, because every marker has to be one of the `n` participants, so each player appears twice: once as a potential marker, once as a potential target. A marker may mark any player except themself, so every marker connects to every target except their own copy.

What we want is to pair each player in the second group with exactly one marker from the first group. That is exactly a maximum matching question, and Kuhn's algorithm solves it directly, with no modification to the problem.

The graph:

* the markers that are still free become the left vertices, a set $U$; that is `B` from the First Instinct
* the players that are still unmarked become the right vertices, a set $V$; that is `A`
* an edge joins every marker in $U$ to every player in $V$, except when they are the same player
* presets are not in the graph at all. Their marker ids are already excluded from $U$ and their players are already excluded from $V$; they are written back into the matches at the end

The graph has $2n$ vertices, of which only $|A| + |B|$ are active, and $|A| = |B|$. I number the left vertices $1 \dots n$ and the right vertices $n + 1 \dots 2n$ so that a single dict can hold both sides. For e.g. `n = 4`, player 1 can mark players 2, 3 and 4, therefore the edges leaving the left copy of player 1 are `[(1,6), (1,7), (1,8)]`.

```py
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
            edge_list.append((i, j + n))

    # build the adjacency list
    adjacency_list: dict[int, list[int]] = {(i + 1): [] for i in range(n*2)}

    # only left -> right; going back right -> left uses the matches dict
    for u, v in edge_list:
        adjacency_list[u].append(v)
```

The matches:

* key: right vertex (being marked)
* value: left vertex (marker)

Keying by the right vertex is what makes the output trivial, because `matches[i + n]` is the marker of player `i`. And since $|A| = |B|$, it is all or nothing: a valid completion exists exactly when a perfect matching exists.

Kuhn's algorithm, in the BFS flavour used here:

1. iterate each left vertex $u$
2. if $u$ is already matched, i.e. `u in matches.values()`, continue to the next left vertex
3. find an augmenting path from $u$, i.e. an alternating path from a free left vertex to a free right vertex
4. flip the path, which grows the matching by one
5. if no augmenting path is found, $u$ stays unmatched and we move on to the next left vertex

```py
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
```

The search keeps `visited_left` and `visited_right` so that each vertex is explored at most once per search, and `parent` to rebuild the path backwards from the free right vertex it ends on.

The path comes back right to left, alternating right, left, right, left..., so the flip pairs `(path[0], path[1])`, `(path[2], path[3])`, and so on. Each pair becomes one matched edge in the new matching: the free right vertex at the head gains a marker, and every right vertex in the middle keeps exactly one because its previous marker moved to the slot before it. That is how the matching grows by one.

The rest of `using_kuhn` runs that loop and builds the output:

```py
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
```

The output is `matches[i + n]` for every player `i`, with the presets merged back in. If any player has no marker, the matching is not perfect, so there is no valid completion and we return `None`.

Why a single pass over the left vertices is enough:

* Berge's lemma: a matching is maximum if and only if no augmenting path exists, and every flip grows the matching by exactly one
* after the first `k` left vertices have been processed, the matching is already maximum for those `k` vertices, so one pass finds the maximum matching overall
* the impossible case needs no special detection. If some right vertex is left unmatched, no perfect matching exists, and for this problem that only ever happens when $|A| = |B| = 1$ and it is the same player, which is Example 4

The cost is $O(V \cdot E)$ with $V = 2n$ and $E \le n(n - 1)$, which is far inside the constraints.

This is a longer but surest way to find the matching.

### Faster and Shorter

Kuhn's algorithm searches for the matching. Here that search is not needed. The shift from the First Instinct is already a matching apart from its self-marks, and repairing a self-mark is the same flip we used in Kuhn's algorithm.

There are two cases.

**Case 1: the shift is clean.** No self-mark appears, the shifted pairing is already a valid completion, and nothing changes.

**Case 2: the shift self-marks.** The shift is nearly a valid completion: every unmarked player holds a marker, every marker is used exactly once, and the only wrong pairs are the self-marks. Take one of them, player `p` marked by marker `p`, and set that pair aside. Two things become free at the same time:

* player `p` has no marker, a free right vertex
* marker `p` is not used by anyone, a free left vertex

so each self-mark is exactly one missing edge, with a free right vertex and a free left vertex waiting for it. That is the pair of ends an augmenting path starts and ends with. Marker `p` cannot be the marker for player `p`, since that is the pairing we just removed, so the path has to route through someone else, and it always can when $|A| \ge 2$:

* some other player `q` holds some marker `t`
* marker `p` may mark `q`, because $p \neq q$
* marker `t` may mark `p`, because $t \neq p$; if `t` were `p`, marker `p` would sit in two slots, and the shift is a permutation of `B`

The path is player `p` → marker `t` → player `q` → marker `p`, and flipping it gives `p` the marker `t` and `q` the marker `p`. That is exactly the swap in the code, and Example 3 is the smallest case:

```py
n: int = 4
marked_by: list[int | None] = [3, None, None, None]
```

* `A = [2, 3, 4]`, `B = [1, 2, 4]`, and the shift gives `[2, 4, 1]`
* player 2 is the self-mark, so `p = 2`, and the next slot holds marker 4 for player 3, so `t = 4` and `q = 3`
* after the flip, player 2 is marked by 4 and player 3 is marked by 2, i.e. the shifted list becomes `[4, 2, 1]`
* the answer is `[3, 4, 2, 1]`, one of the outputs Example 3 accepts

In the Second Instinct an augmenting path can wind through many matched pairs, which is why the BFS has to search for one. Here the path is always the short one above: the graph forbids only the self-edge, so one hop away from player `p` there is always another player holding a marker that may legally mark `p`, and the free marker `p` may legally mark whoever hands it over. Nothing is left to search for, only this one flip to make. If `q` is self-marked as well, then `q` is free on both sides too, the path is a single edge, and one swap repairs two slots at once.

One self-mark is not the worst case. The shift can self-mark up to $|A| - 1$ players; for e.g. `n = 8, marked_by = [8, None, None, None, None, None, None, None]`, the shift gives `[2, 3, 4, 5, 6, 7, 1]` and self-marks players 2 through 7. Each self-mark contributes one free right vertex and one free left vertex, so the same flip simply repeats, and one pass over the slots is enough:

* `assign_markers_on_unassigned` stays a permutation of `B`: the shift is a rotation and a swap only exchanges two of its values, so every unmarked player still gets a distinct marker
* the swap fixes the colliding slot: the value in it is `p`, and no other slot holds `p`, since the list is a permutation of `B`, so whatever arrives there is not `p`
* the swap does not break the other slot: it receives `p`, and that slot belongs to a player other than `p`, because all ids in `A` are distinct

Two neighbouring self-marks cancel with a single swap: `A = [2, 3, 4]` and `B = [1, 2, 3]` shift to `[2, 3, 1]`, and swapping slot 0 with slot 1 makes it `[3, 2, 1]`, which is legal at both.

The complete algorithm in python:

```py linenums="1"
def assign_markers(n: int, marked_by: list[int | None]) -> list[int] | None:
    
    # single player
    if (n == 1):
        return [1]
    
    # the unmarked players
    A: list[int] = [i + 1 for i in range(n) if marked_by[i] is None]
    
    # the marker ids that are already taken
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
    
    # greedily assign markers on unassigned
    assign_markers_on_unassigned: list[int] = []
    for i, _ in enumerate(A):
        assign_markers_on_unassigned.append(B[(i + 1) % len(B)])
        
    # check if collide
    for i, not_marked in enumerate(A):
        # swap if collides
        if (assign_markers_on_unassigned[i] == not_marked):
            j: int = (i + 1) % len(assign_markers_on_unassigned) # wraps back to 0 at the last slot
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
```

The cost is $O(n)$: one pass each to build $A$ and $B$, one to shift, and one more to repair, and it builds a fresh list so `marked_by` is never modified, which the problem requires.

Because the repair never fails once $|A| \ge 2$, a valid completion always exists in that case. The only impossible input is $|A| = |B| = 1$ where the single unmarked player is also the only id left over, which is Example 4, and the code checks that before the greedy runs.

## Additional Info

**Hat Check Problem — Counting Derangements**

This is a known problem with the props swapped: hand `n` hats back to `n` people so that nobody gets their own hat. It is counted rather than constructed, and the count is the number of derangements of an `n`–element set, written `!n` by the source and $D_{n}$ below.

Our own no-preset case is exactly that problem. When every entry of `marked_by` is `None`, every valid answer is a derangement, so the number of accepted outputs for `n` players is $D_{n}$. For Example 5 that is $D_{3} = 2$, which is why the Sample Tests block accepts exactly `[2, 3, 1]` and `[3, 1, 2]`. A derangement exists for every $n \ge 2$, so with no presets the puzzle is never impossible.

Quoted from the [Hat Check Problem](https://www.techiedelight.com/hat-check-problem/) article:

Given a positive number `n`, find the total number of ways in which n hats can be returned to n people such that no hat makes it back to its owner.

This problem is known as the hat–check problem and can be solved by counting the number `!n` of derangements of an `n`–element set. A derangement is a permutation of a set's elements, such that no element appears in its original position.

For Example
```
Input:  3–hat set [h1, h2, h3]
Output: The total number of derangements !3 is 2
- [h3, h1, h2]
- [h2, h3, h1]
```

Solution
```py
# Recursive function to count the derangements of an n–element set
def derangements(n):

    # base case
    if n == 1 or n == 2:
        return n - 1

    # recur using the recurrence relation
    return (n - 1) * (derangements(n - 1) + derangements(n - 2))
```

If factorial has the formula:

$$
n! = n \times (n - 1) \times (n - 2) \times ... \times 1
$$

Then derangement has the formula:

$$
D_{n} = n! \sum_{k=0}^{n}{ \frac{ \left(-1 \right)^{k} }{ k! } } = n! \left( 1 - \frac{1}{1!} + \frac{1}{2!} - \frac{1}{3!} + ... + \frac{ \left( -1 \right)^{n} }{n!} \right)
$$

And the recursive formula is:

$$
D_{n} = (n - 1)(D_{n - 1} + D_{n - 2}) \text{ with base cases } D_{1} = 0 \text{ and } D_{2} = 1
$$

Pick the markers at random and about one attempt in three is already a valid answer, since $D_{n} / n!$ is within a few thousandths of $\frac{1}{e}$ by $n = 5$ — which is also why the shift from the First Instinct so often needs no repair.

## Sample Tests

```py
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
    actual_output == [2, 3, 1] or
    actual_output == [3, 1, 2]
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
```

## References

* [Hat Check Problem](https://www.techiedelight.com/hat-check-problem/)

* [Wikipedia — Derangement](https://en.wikipedia.org/wiki/Derangement)

## Acknowledgement

Reviewed by ISTA-DASLab/Qwen3.8 Flash Next GSQ RCO, with DeepSeek AI model helping on the correctness of the algorithms and of the derangement formulas in Additional Info.
