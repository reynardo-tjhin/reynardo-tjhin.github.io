---
title: Graphs Basics Part III - Bipartite Matching
slug: graphs-basics-part-iii
date: 2026-10-26
categories:
- Data Structures and Algorithms
description: Basics of Graphs Part III - Bipartite Matching
comments: true
---

# Graphs Basics Part III: Bipartite Matching

Part II ended with a graph in an adjacency list and two ways to walk it. This part matches vertices instead - bipartite graphs, a BFS 2-colouring check, Hall's marriage theorem, augmenting paths, and Kuhn's algorithm in Python.

<!-- more -->

## Definitions

### Bipartite Graphs

A bipartite graph is a graph whose vertices can be divided into two disjoint and independent sets $U$ and $V$. Every edge connects a vertex in $U$ to one in $V$. An independent set is a set of vertices where no two of them are adjacent - no edge joins any pair inside it ([source](https://en.wikipedia.org/wiki/Independent_set_(graph_theory))). $U$ and $V$ are called the parts (or sides) of the graph; the pair $(U, V)$ is called a bipartition.

<!-- BEGIN bipartite / non-bipartite figures -------------------------------------
     Styles: docs/stylesheets/extra.css (the .bp rules, already linked by extra_css
     in mkdocs.yml). There is no JavaScript here: both drawings are static.
     Each <div class="bp"> is self-contained - move it anywhere in the post. Keep
     the <p class="bp-legend"> inside its div: it renders as the caption row along
     the bottom of the card.
     Legend labels are plain text - rewrite them freely.
     Do not put blank lines inside a card: the whole card is one raw-HTML block,
     and Python-Markdown stops reading it at the first blank line.
     Coordinates are in viewBox units (620 x 300); r=24 circles, labels 22px.
 ------------------------------------------------------------------- END BEGIN -->
<div class="bp">
<figure class="bp-figure">
<svg viewBox="0 0 620 300" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="Bipartite graph. Part U holds vertices A and B; part V holds vertices C, D and E. Every edge joins a vertex of U to a vertex of V.">
    <rect class="bp-region" x="40" y="28" width="200" height="244" rx="12"></rect>
    <rect class="bp-region" x="340" y="28" width="240" height="244" rx="12"></rect>
    <text class="bp-region-label" x="140" y="19" text-anchor="middle">U</text>
    <text class="bp-region-label" x="460" y="19" text-anchor="middle">V</text>
    <g class="bp-edges">
        <line class="bp-edge" x1="140" y1="95" x2="460" y2="70"></line>
        <line class="bp-edge" x1="140" y1="205" x2="460" y2="150"></line>
        <line class="bp-edge" x1="140" y1="205" x2="460" y2="230"></line>
    </g>
    <g class="bp-nodes">
        <g class="bp-node is-a">
            <circle cx="140" cy="95" r="24"></circle>
            <text x="140" y="95" text-anchor="middle" dy="0.35em">A</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="205" r="24"></circle>
            <text x="140" y="205" text-anchor="middle" dy="0.35em">B</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="70" r="24"></circle>
            <text x="460" y="70" text-anchor="middle" dy="0.35em">C</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="150" r="24"></circle>
            <text x="460" y="150" text-anchor="middle" dy="0.35em">D</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="230" r="24"></circle>
            <text x="460" y="230" text-anchor="middle" dy="0.35em">E</text>
        </g>
    </g>
</svg>
</figure>
<p class="bp-legend">
    <span><span class="bp-swatch is-a"></span>part $U$</span>
    <span><span class="bp-swatch is-b"></span>part $V$</span>
    <span><span class="bp-swatch is-edge"></span>every edge joins a vertex of $U$ to a vertex of $V$</span>
</p>
</div>

If an edge joins two vertices of $U$ (or of $V$), for e.g. $A-B$, then that particular division is not a bipartition. That does not yet mean the graph is not bipartite - as long as *some* division works, the graph is bipartite. For example, a path $A$-$B$-$C$ drawn with $U = \{A, B\}$ and $V = \{C\}$ has an edge inside $U$, but the graph is still bipartite - put $A$ and $C$ in one part and $B$ in the other.

The test for bipartiteness is about cycles, not about how the graph is drawn. A graph is bipartite **if and only if** it contains no cycle of odd length. Asratian, Denley and Häggkvist attribute this characterisation to a 1916 paper by Dénes Kőnig ([source](https://en.wikipedia.org/wiki/Bipartite_graph#Characterization)). Equivalently, a graph is bipartite **if and only if** it can be coloured with at most 2 colours so that adjacent vertices get different colours.

<div class="bp">
<figure class="bp-figure">
<svg viewBox="0 0 620 300" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="Triangle on vertices A, B and C. A and B are drawn in part U and C in part V. Not a bipartite graph, because a triangle is a cycle of odd length.">
    <rect class="bp-region" x="40" y="28" width="200" height="244" rx="12"></rect>
    <rect class="bp-region" x="340" y="28" width="240" height="244" rx="12"></rect>
    <text class="bp-region-label" x="140" y="19" text-anchor="middle">U</text>
    <text class="bp-region-label" x="460" y="19" text-anchor="middle">V</text>
    <g class="bp-edges">
        <line class="bp-edge" x1="140" y1="85" x2="460" y2="150"></line>
        <line class="bp-edge" x1="140" y1="215" x2="460" y2="150"></line>
        <line class="bp-edge is-conflict" x1="140" y1="85" x2="140" y2="215"></line>
    </g>
    <g class="bp-nodes">
        <g class="bp-node is-a">
            <circle cx="140" cy="85" r="24"></circle>
            <text x="140" y="85" text-anchor="middle" dy="0.35em">A</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="215" r="24"></circle>
            <text x="140" y="215" text-anchor="middle" dy="0.35em">B</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="150" r="24"></circle>
            <text x="460" y="150" text-anchor="middle" dy="0.35em">C</text>
        </g>
    </g>
</svg>
</figure>
<p class="bp-legend">
    <span><span class="bp-swatch is-a"></span>part $U$</span>
    <span><span class="bp-swatch is-b"></span>part $V$</span>
    <span><span class="bp-swatch is-conflict"></span>triangle: no way of splitting the vertices into two parts avoids an edge inside one part</span>
</p>
</div>

Some consequences of that test:

* Every tree is bipartite - a tree has no cycles at all, so it cannot have an odd one.

* A cycle graph is bipartite exactly when it has an even number of vertices.

* A graph is bipartite if and only if each of its connected components is bipartite. This is why the BFS code below tries every vertex as a start ([source](https://people.math.sc.edu/sumner/math575spring2009/handouts/Bipartite%20graphs.pdf)).

A bipartite graph is often written as $G = (U, V, E)$: $U$ and $V$ are the two parts that together make up the vertex set, and $E$ is the set of edges. Writing it this way also pins down which bipartition we mean, since a disconnected graph can have more than one. $|U|$ means the cardinality of $U$, in other words, the number of vertices in the set $U$. If $|U| = |V|$, the graph is called a balanced bipartite graph.

### Checking Bipartiteness Using BFS 2-Colouring

A graph can be determined as bipartite if we can colour the vertices alternately. The idea is to use BFS (or DFS) to assign alternating colours to adjacent vertices. If the search encounters an odd-length cycle where adjacent vertices require the same colour, the graph is not 2-colourable, hence it is not a bipartite graph. What the search actually finds first is an edge whose two endpoints already carry the same colour. That edge is what proves the odd cycle exists: together with the two BFS paths from its endpoints back to their lowest common ancestor, it forms a cycle of odd length ([source](https://en.wikipedia.org/wiki/Bipartite_graph#Testing_bipartiteness)).

The below code shows the BFS 2-Colouring. Each vertex is represented with an integer, and it is a normal BFS traversal with extra conditions. The `colour` dict also acts as a `visited` set to track whether the vertex is already visited, so a vertex that is already in `colour` is never added to `colour` or to the queue again. While traversing the current vertex's neighbours, we handle two cases:

* If the current vertex is coloured and its neighbour has the same colour (`elif (colour[v] == colour[current_node])`), then the graph cannot be coloured alternately. Therefore, the graph is not bipartite.

* If the neighbour is not visited (`v not in colour`), then we assign the neighbour's colour to the opposite of the current node (`colour[v] = 1 - colour[current_node]`) and append it to the queue for later traversal.

The below code has a smart trick. Since 2-colouring involves 2 colours (binary), we can represent them as `0` and `1`. Hence, if the current node's colour is `1`, its neighbour needs to be `0`, and `1 - 1` gives `0`. Otherwise, if it is `0`, `1 - 0` gives `1`. The alternation is implemented by `1 - colour[current_node]`.

```py linenums="1"
def two_colour(adjacency_list: dict[int, list[int]]) -> bool:
    
    # initialise the variables
    # key: the integer value representing the vertex in the graph
    # value: the colour (0 and 1)
    colour: dict[int, int] = {}
    
    # iterate each vertex to cover for disconnected graphs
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
```

### Matching

A matching in a graph is a set of edges with no shared endpoints, in other words each vertex is an endpoint of at most one edge in the set ([source](https://en.wikipedia.org/wiki/Matching_(graph_theory))). A vertex that is an endpoint of one of those edges is matched, also called saturated, and a vertex that is not is unmatched, also called unsaturated. The size of a matching is the number of edges it contains.

For a bipartite graph with parts $U$ and $V$, the notion this post is mostly about is a matching of $U$: a subset of the edges such that each vertex of $U$ belongs to exactly one edge of the subset, and no vertex of $V$ belongs to more than one edge of the subset ([source](https://discrete.openmathbooks.org/dmoi3/sec_matchings.html)). Hall's marriage theorem below is a test for exactly when such a matching exists. That source writes the two parts as $A$ and $B$, and the algorithm sections further down write them as left and right; all three names mean the same two sides.

**<u>Maximum Matching</u>**: A maximum matching is a matching that contains the largest possible number of edges, and there may be several of them ([source](https://en.wikipedia.org/wiki/Matching_(graph_theory))). Kuhn's algorithm at the end of this post computes one. The two notions connect like this: a matching of $U$ exists if and only if a maximum matching has size $|U|$. When $|U| = |V|$, a matching of $U$ covers every vertex of the graph, and is called a perfect matching.

Usually the two parts are the same size, $|U| = |V|$, which is the balanced case from the Definitions section above; *Discrete Mathematics: An Open Introduction* makes the same assumption in practice ([source](https://discrete.openmathbooks.org/dmoi3/sec_matchings.html)). Real-world problems are often unbalanced, with $|U| > |V|$ or $|U| < |V|$: five job seekers competing for three open positions, say. The mismatch puts a hard limit on what can be covered. A matching of $U$ forces $|V| \ge |U|$, because every neighbour of a vertex in $U$ lies inside $V$. So when $|U| > |V|$ there is not enough on the other side, and at least one vertex of $U$ must stay unmatched.

**<u>Neighbour</u>**: A neighbour of a vertex $u$ is the adjacent vertex that vertex $u$ is right next to (or has an edge to). For a set of vertices $S$, we write $N(S)$ for the set of all neighbours of vertices in $S$, that is, all vertices on the other side that are adjacent to at least one vertex of $S$. The next section states Hall's condition in terms of $N(S)$.

## Hall's Marriage Theorem

In 1935, Philip Hall proved the following theorem ([source](https://discrete.openmathbooks.org/dmoi3/sec_matchings.html)).

Let $G$ be a bipartite graph with sets $A$ and $B$. Then $G$ has a matching of $A$ if and only if

$$
|N(S)| \geq |S|
$$

for all $S \subseteq A$.

The inequality is called Hall's condition ([source](https://en.wikipedia.org/wiki/Hall's_marriage_theorem)). Read in plain language: pick any group of vertices from $A$, then count the vertices in $B$ that are adjacent to at least one of them, and that count must be at least the size of the group. In the job seekers framing, any set of $n$ job seekers must like at least $n$ positions between them.

<!-- BEGIN Hall figure - the viewBox is 620 x 420 because eight vertices do not fit in 620 x 300.
     V: {a, b, c, d, 1, 2, 3, 4}; part A = {a, b, c, d}, part B = {1, 2, 3, 4}
     E: [(a,1), (a,3), (a,4), (b,2), (c,1), (c,2), (c,3), (c,4), (d,2)]
     Vertex order follows the book's figure. Graph taken from DMOI 3e, section 4.6, already cited in References.
-->
<div class="bp">
<figure class="bp-figure">
<svg viewBox="0 0 620 420" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="Bipartite graph. Part A holds a, b, c, d top to bottom; part B holds 1, 2, 3, 4 top to bottom. Grey edges: a-1, a-3, a-4, c-1, c-2, c-3, c-4. Red edges: b-2 and d-2. Both b and d are adjacent only to 2, so for S equal to b and d the neighbour set N(S) is just 2, giving |N(S)| equal to 1, less than |S| equal to 2, so Hall's condition fails.">
    <rect class="bp-region" x="40" y="28" width="200" height="364" rx="12"></rect>
    <rect class="bp-region" x="340" y="28" width="240" height="364" rx="12"></rect>
    <text class="bp-region-label" x="140" y="19" text-anchor="middle">A</text>
    <text class="bp-region-label" x="460" y="19" text-anchor="middle">B</text>
    <g class="bp-edges">
        <line class="bp-edge" x1="140" y1="85" x2="460" y2="85"></line>
        <line class="bp-edge" x1="140" y1="85" x2="460" y2="265"></line>
        <line class="bp-edge" x1="140" y1="85" x2="460" y2="355"></line>
        <line class="bp-edge" x1="140" y1="265" x2="460" y2="85"></line>
        <line class="bp-edge" x1="140" y1="265" x2="460" y2="175"></line>
        <line class="bp-edge" x1="140" y1="265" x2="460" y2="265"></line>
        <line class="bp-edge" x1="140" y1="265" x2="460" y2="355"></line>
        <line class="bp-edge is-conflict" x1="140" y1="175" x2="460" y2="175"></line>
        <line class="bp-edge is-conflict" x1="140" y1="355" x2="460" y2="175"></line>
    </g>
    <g class="bp-nodes">
        <g class="bp-node is-a">
            <circle cx="140" cy="85" r="24"></circle>
            <text x="140" y="85" text-anchor="middle" dy="0.35em">a</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="175" r="24"></circle>
            <text x="140" y="175" text-anchor="middle" dy="0.35em">b</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="265" r="24"></circle>
            <text x="140" y="265" text-anchor="middle" dy="0.35em">c</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="355" r="24"></circle>
            <text x="140" y="355" text-anchor="middle" dy="0.35em">d</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="85" r="24"></circle>
            <text x="460" y="85" text-anchor="middle" dy="0.35em">1</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="175" r="24"></circle>
            <text x="460" y="175" text-anchor="middle" dy="0.35em">2</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="265" r="24"></circle>
            <text x="460" y="265" text-anchor="middle" dy="0.35em">3</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="355" r="24"></circle>
            <text x="460" y="355" text-anchor="middle" dy="0.35em">4</text>
        </g>
    </g>
</svg>
</figure>
<p class="bp-legend">
    <span><span class="bp-swatch is-a"></span>part $A$, four job seekers</span>
    <span><span class="bp-swatch is-b"></span>part $B$, four positions</span>
    <span><span class="bp-swatch is-conflict"></span>$b$ and $d$ each only reach $2$</span>
</p>
</div>


* When $S = \{a\}, N(S) = \{1, 3, 4\}$, $|S|=1$ and $|N(S)|=3$, therefore, $|N(S)| \geq |S|$.

* When $S = \{a, c\}, N(S) = \{1, 2, 3, 4\}$, $|S|=2$ and $|N(S)|=4$, therefore, $|N(S)| \geq |S|$.

* However, when $S = \{b, d\}, N(S) = \{2\}$, $|S|=2$ and $|N(S)|=1$, therefore, $|N(S)| \leq |S|$. Hall's condition fails, so no matching of $A$ exists, and the best this graph can do is three edges, for example $\{(a, 1), (c, 3), (b, 2)\}$.

The graph is the one in the activities of section 4.6 of the book cited above ([source](https://discrete.openmathbooks.org/dmoi3/sec_matchings.html)).

Why the condition is necessary is the easy direction. If some set $S$ of $n$ vertices has $n-1$ or fewer neighbours, those $n$ vertices cannot each take a different neighbour; two job seekers who both like only the same one position cannot both be placed. Hall's theorem is the surprising converse: the obvious necessary condition is also sufficient, so avoiding every counting obstruction is enough to guarantee a matching of $A$. Taking $S = A$ also gives $|B| \ge |A|$, since $N(A) \subseteq B$.

We will not prove it here; there are quite a few proofs, and the book cited above points to several. What matters for the rest of this post is how the theorem should not be used: checking the condition means testing all $2^{|A|}$ subsets of $A$, hopeless for anything but tiny graphs. The next sections build the matching directly, one augmenting path at a time.

## Augmenting Path

### Definition

An augmenting path is defined relative to a matching, so fix one first. Let $M$ be the matching we have at some moment. A path is an augmenting path with respect to $M$ when ([source](https://en.wikipedia.org/wiki/Matching_(graph_theory))):

1. it starts at an unmatched vertex and ends at an unmatched vertex, and
2. it alternates between edges *not* in the matching and edges *in* the matching.

Unmatched vertices are also called free vertices. Because both ends of an augmenting path are free, its edges start and end outside $M$, so the path has one more edge outside $M$ than inside it. Now switch the status of every edge along the path: the edges in $M$ step out, the edges outside $M$ step in. That gives a matching with exactly one more edge than $M$, which is where the name augmenting comes from, and it is the flip step in Kuhn's algorithm.

The other half of the idea is that not finding one is useful too. Berge's theorem states that a matching is maximum if and only if no augmenting path exists with respect to it ([source](https://en.wikipedia.org/wiki/Berge%27s_theorem)). So the search in this post is not a heuristic: every augmenting path it finds grows the matching by one edge, and a graph where no augmenting path exists at all already holds a maximum matching.

<div class="bp">
<figure class="bp-figure">
<svg viewBox="0 0 620 300" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="Bipartite graph. Part L holds A and B, part R holds C and D. The matching M is the single edge A-C, drawn dashed. The augmenting path B-C-A-D alternates unmatched, matched, unmatched, and both its ends, B and D, are unmatched.">
    <text class="bp-region-label" x="140" y="40" text-anchor="middle">L</text>
    <text class="bp-region-label" x="460" y="40" text-anchor="middle">R</text>
    <g class="bp-edges">
        <line class="bp-edge" x1="140" y1="95" x2="460" y2="95"></line>
        <line class="bp-edge" x1="140" y1="205" x2="460" y2="205"></line>
        <line class="bp-edge is-match" x1="140" y1="95" x2="460" y2="205"></line>
    </g>
    <g class="bp-nodes">
        <g class="bp-node is-a">
            <circle cx="140" cy="95" r="24"></circle>
            <text x="140" y="95" text-anchor="middle" dy="0.35em">A</text>
        </g>
        <g class="bp-node is-a">
            <circle cx="140" cy="205" r="24"></circle>
            <text x="140" y="205" text-anchor="middle" dy="0.35em">B</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="205" r="24"></circle>
            <text x="460" y="205" text-anchor="middle" dy="0.35em">C</text>
        </g>
        <g class="bp-node is-b">
            <circle cx="460" cy="95" r="24"></circle>
            <text x="460" y="95" text-anchor="middle" dy="0.35em">D</text>
        </g>
    </g>
    <text class="bp-region-label" x="66" y="213" text-anchor="middle">free</text>
    <text class="bp-region-label" x="540" y="103" text-anchor="middle">free</text>
</svg>
</figure>
<p class="bp-legend">
    <span><span class="bp-swatch is-a"></span>part $L$</span>
    <span><span class="bp-swatch is-b"></span>part $R$</span>
    <span><span class="bp-swatch is-match"></span>in $M$ now, leaves $M$</span>
    <span><span class="bp-swatch is-edge"></span>not in $M$ now, both enter $M$</span>
</p>
</div>

Here $M = \{(A, C)\}$ has a single edge. The path $B$-$C$-$A$-$D$ starts free and ends free, and its edges step out of $M$, into $M$ and out again. Flipping all three gives $M' = \{(B, C), (A, D)\}$, and now every vertex is matched, so no augmenting path can exist and $M'$ is maximum.

### Why Bipartite Helps

Why is this easy in a bipartite graph? By the definition of a bipartite graph, the graph has a left side $L$ and a right side $R$, and every edge goes between $L$ and $R$ ([source](https://en.wikipedia.org/wiki/Bipartite_graph)). So from a left vertex we always step to a right vertex, and vice versa.

An augmenting path that starts on the left must therefore end on the right. Its edges alternate between the two sides, so the two free ends sit one on each side, and the path always has an odd number of edges. That is why the search only needs to start from free left vertices.

A right vertex has exactly *one* matched edge, the one binding it to its matched left partner, but only when it is matched at all. So once we step into a right vertex, **<u>either it is the free end we are looking for and the path stops there, or the only way forward along an alternating path is that matched edge, which leads to a single left vertex</u>**.

Conclusion: we only need to *expand* left vertices; right vertices are either a dead end (already visited), a stepping stone via their match, or the free end that finishes the path.

### How Matches are Stored

The matching $M$ from the sections above is one dict in the code below, called `matches`. It is indexed by RIGHT vertex, and each key is that vertex's own id, so no lookup needs an offset. A right vertex is a key exactly when it is matched, and its value is the left vertex it is matched to:

* `matches.get(u) is None` -> that right vertex is currently unmatched, the free right vertex the search is trying to reach.
* `matches.get(u) == w`    -> that right vertex is matched to left vertex `w`.

Only matched right vertices are keys, so the dict holds exactly as many entries as the current matching has edges. We index by right vertex (not left) because the search asks "who is this right vertex matched to?" far more often. Every read inside the BFS loop is by right vertex, and the only place that writes `matches` is the flip step. Membership is the one thing to keep straight: `u in matches` asks about a right vertex while `u in matches.values()` asks about a left vertex, and the code uses both.

### The Three Cases

The search strategy is a BFS over left vertices. For each right neighbour `u` of the current left vertex `v`, three things can happen, and the three blocks below are the exact lines from the `find_augmenting_path` listing further down. A right vertex that is not skipped is marked with `visited_right.add(u)` and gets a parent with `parent[u] = v`, and that parent record is what lets case 2 walk the path back.

1. case 1. `u` already visited -> skip it. A BFS reaches `u` by its shortest alternating route the first time, and any later route lands on the same matched left partner, so skipping loses nothing.

    ```py
    if u in visited_right: continue
    ```

2. case 2. `u` unmatched -> `u` is the free right end of the path; walk back through `parent` and return the path. The list comes back in reverse, free right vertex first and `start_left_vertex` last, and it always holds an even number of vertices.

    ```py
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
    ```

3. case 3. `u` matched to left `w` -> `w` is the only continuation; enqueue it if not yet visited. This is the conclusion from Why Bipartite Helps above, a matched right vertex has exactly one matched edge, so the search never branches here.

    ```py
    w: int = matches.get(u)
    if (w not in visited_left):
        visited_left.add(w)
        parent[w] = u
        queue.append(w)
    ```

### Full Search

Putting the three cases together gives one function. It takes the graph as an adjacency list holding both directions, so `adjacency_list.get(v)` returns a left vertex's right neighbours, the free left vertex `start_left_vertex` the search grows out of, and `matches`, the dict described in How Matches are Stored above. The precondition from Definition is asserted rather than assumed, and the function returns the augmenting path as a list, free right vertex first and `start_left_vertex` last, ready for the flip step.

The queue is the BFS frontier of left vertices whose neighbours still need inspecting. Only left vertices are ever pushed and popped, which is the conclusion from Why Bipartite Helps above, and the step to the right side is implicit inside the loop.

Two records hold the search. `visited_left` and `visited_right` stay apart so it is obvious which side a vertex belongs to and so no left vertex is ever enqueued twice. `parent` records the vertex each one was reached from along the alternating path, and it is written in two places, `parent[u] = v` for a right vertex in the second step of The Three Cases and `parent[w] = u` for a left vertex in case 3. That is the whole reconstruction record: case 2 walks it backwards, and because `start_left_vertex` is never written into it, the walk stops exactly there.

The last line returns an empty list, which is what the loop reaches when the queue runs dry without ever hitting a free right vertex. That says no augmenting path exists *from that start vertex*, not that the matching is maximum, other free left vertices may still have one of their own. The caller has to keep trying free left vertices until they all come back empty, and only then is the matching maximum, which is what Kuhn's algorithm does next.

```py linenums="1"
def find_augmenting_path(adjacency_list: dict[int, list[int]], start_left_vertex: int, matches: dict[int, int]) -> list[int]:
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
```

## Kuhn's Algorithm

Kuhn's algorithm solves the maximum bipartite matching problem: given a bipartite graph, return a matching with as many edges as possible ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)). It is a direct application of Berge's theorem from the section above. Start from the empty matching, then for as long as an augmenting path can still be found, flip it, and stop once the searches come back empty.

The search here uses BFS rather than DFS, and it is still Kuhn's algorithm. The traversal that finds one augmenting path may be depth-first or breadth-first, and depth-first is the one usually chosen because it is easier to write ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)). What makes the algorithm Kuhn's is the loop that sits around that search, one attempt per left vertex.

The idea:

1. Iterate over the left vertices (or the right vertices, both sides play the same role, but the code picks the left side).

2. Find the augmenting path starting from that left vertex.

3. Flip the edges.

    ```py
    # flip the vertices in the augmenting path
    i: int = 0
    while (i < len(augmenting_path)):
        
        right_vertex: int = augmenting_path[i]
        left_vertex: int = augmenting_path[i + 1]
        
        matches[right_vertex] = left_vertex
        i += 2
    ```

4. Repeat with the next left vertex.

Two things in that flip block are easy to miss. `augmenting_path[i]` is a right vertex and `augmenting_path[i + 1]` is a left vertex only because `find_augmenting_path` returns the path free right vertex first, the order stated in The Three Cases above. And the block never deletes a key. Every right vertex on the path except the free end was matched before and stays matched afterwards, only its partner changes, so each iteration overwrites one entry and the last iteration adds a new one. The matching grows by exactly one edge, the same $M$ to $M'$ move shown in the figure under Definition above.

The rest is that search wrapped in one loop over the left vertices. `matches` starts empty, which is the empty matching, and `if (u in matches.values()): continue` skips a left vertex that an earlier flip has already matched, the same skip the source describes ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)). The last block rebuilds the pairs as `(left, right)` tuples because `matches` stores them the other way round.

```py
def kuhn_algorithm(adjacency_list: dict[int, list[int]], left_vertices: list[int]) -> list[tuple[int, int]]:
    
    # key: right vertex
    # value: left vertex
    matches: dict[int, int] = {}

    # iterate the left vertices    
    for u in left_vertices:
        if (u in matches.values()): continue
                
        # find augmenting path
        augmenting_path: list[int] = find_augmenting_path(adjacency_list, u, matches)
        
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
```

This is the caller that Full Search asked for, keep trying free left vertices until they all come back empty. One pass over the left vertices is enough, once each of them has been tried the matching is maximum ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)).

The running time follows from the two parts. Each search is a BFS, so it costs $O(n + m)$ on a graph with $n$ vertices and $m$ edges, and there are at most $|L|$ searches, so the whole algorithm is $O(|L| \cdot (n + m))$. The source states the same bound as $O(n_1 m)$, where $n_1$ is the number of vertices on the side the searches start from ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)). Hopcroft–Karp instead finds a maximal set of shortest augmenting paths per iteration rather than one path per iteration, and runs in $O(m\sqrt{n})$ ([source](https://en.wikipedia.org/wiki/Hopcroft%E2%80%93Karp_algorithm)), so what is written here is the simple version rather than the fast one. One detail places this implementation slightly above that bound, `u in matches.values()` scans the dict values linearly, so the skip test alone costs $O(n)$ per left vertex and $O(n^2)$ over the whole pass.

## Cheatsheet

The table below matches each problem type with the algorithms commonly used to solve it. In this blog post we focus on the first row, maximum cardinality matching, and we already assume that the graph is bipartite.

| Problem type | Common Algorithms | Basic Idea |
|--------------|-------------------|------------|
| Maximum cardinality, bipartite graph | Kuhn's algorithm, Hopcroft–Karp | Find augmenting paths and increase the matching size |
| Maximum cardinality, general graph | Edmonds’ blossom algorithm, Micali–Vazirani | Handle odd cycles by contracting "blossoms" |
| Maximum/minimum weight, bipartite graph | Hungarian algorithm (Kuhn–Munkres), successive shortest augmenting paths, Gabow–Tarjan | Solve the assignment problem using dual variables/potentials |
| Maximum/minimum weight, general graph | Weighted blossom algorithm, Gabow's $O(V^3)$ algorithm, Galil–Micali–Gabow | Combine blossom contraction with primal–dual weighting |
| Stable matching/preferences | Gale–Shapley deferred acceptance | Match agents according to preference lists, not cardinality or weight |

A few notes on the rows this post does not cover:

* Maximum cardinality, general graph: this rests on the blossom algorithm, developed by Jack Edmonds in 1961 and published in 1965, which contracts odd cycles so the same augmenting path search still works. Micali and Vazirani's 1980 algorithm reaches $O(m\sqrt{n})$ on general graphs, the bound Hopcroft–Karp gets on bipartite ones ([source](https://en.wikipedia.org/wiki/Blossom_algorithm)).
* Maximum weight, bipartite graph: this is the assignment problem. The Hungarian algorithm is Kuhn's 1955 method, renamed Kuhn–Munkres after Munkres' 1957 review, and it is equivalent to the successive shortest path method for min-cost flow; Gabow and Tarjan's scaling algorithms are the faster route ([source](https://en.wikipedia.org/wiki/Hungarian_algorithm)).
* Maximum weight, general graph: the weighted blossom search runs in $O(EV^2)$, Gabow's own algorithm from 1974 runs in $O(V^3)$, and Galil, Micali and Gabow reached $O(EV \log V)$ in 1986 ([source](https://en.wikipedia.org/wiki/Maximum-weight_matching)).
* Stable matching: here the objective is stability rather than size or weight, and Gale and Shapley's deferred acceptance procedure always finds such a matching. It is used in practice for school choice and for assigning medical residents ([source](https://en.wikipedia.org/wiki/Gale%E2%80%93Shapley_algorithm)).

One name collision worth flagging: the Kuhn in Kuhn's algorithm and the Kuhn in Kuhn–Munkres are the same person, Harold W. Kuhn, but they are two different algorithms, and the augmenting path algorithm in this post is a subroutine inside the Hungarian algorithm ([source](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)).

## References

* [Discrete Mathematics An Open Introduction, 3rd edition, §4.6](https://discrete.openmathbooks.org/dmoi3/sec_matchings.html)

* [Can we assign everyone a job? (maximum matchings) | Bipartite Matchings](https://www.youtube.com/watch?v=ELcgI_C1mNM)

* [Wikipedia — Bipartite graph](https://en.wikipedia.org/wiki/Bipartite_graph)

* [Wikipedia — Independent set (graph theory)](https://en.wikipedia.org/wiki/Independent_set_(graph_theory))

* [Wikipedia — Matching (graph theory)](https://en.wikipedia.org/wiki/Matching_(graph_theory))

* [Wikipedia — Hall's marriage theorem](https://en.wikipedia.org/wiki/Hall's_marriage_theorem)

* [Wikipedia — Berge's theorem](https://en.wikipedia.org/wiki/Berge%27s_theorem)

* [Kuhn's Algorithm - Maximum Bipartite Matching, cp-algorithms](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html)

* [Wikipedia — Hopcroft–Karp algorithm](https://en.wikipedia.org/wiki/Hopcroft%E2%80%93Karp_algorithm)

* [Wikipedia — Blossom algorithm](https://en.wikipedia.org/wiki/Blossom_algorithm)

* [Wikipedia — Hungarian algorithm](https://en.wikipedia.org/wiki/Hungarian_algorithm)

* [Wikipedia — Maximum-weight matching](https://en.wikipedia.org/wiki/Maximum-weight_matching)

* [Wikipedia — Gale–Shapley algorithm](https://en.wikipedia.org/wiki/Gale%E2%80%93Shapley_algorithm)

* Diestel, R., *Graph Theory* — free full text at http://diestel-graph-theory.com/

* Asratian, Denley & Häggkvist, *Bipartite Graphs and their Applications*, Cambridge Tracts in Mathematics 131

* Sumner, *An Introduction to Bipartite Graphs* — free full text at https://people.math.sc.edu/sumner/math575spring2009/handouts/Bipartite%20graphs.pdf

* Salvatore, *Bipartite Graphs and Problem Solving* — free full text at https://www.math.uchicago.edu/~may/VIGRE/VIGRE2007/REUPapers/FINALAPP/Salvatore.pdf

* Hall, P. (1935), "On Representatives of Subsets", J. London Math. Soc. 10(1): 26–30, https://doi.org/10.1112/jlms/s1-10.37.26

* Gale, D. & Shapley, L. (1962), "College Admissions and the Stability of Marriage", The American Mathematical Monthly 69(1): 9–15, https://doi.org/10.1080/00029890.1962.11989827

* Galil, Z., Micali, S. & Gabow, H. N. (1986), "An O(EV log V) Algorithm for Finding a Maximal Weighted Matching in General Graphs", SIAM Journal on Computing 15(1): 120–130, https://doi.org/10.1137/0215009

## Acknowledgement

Reviewed by ISTA-DASLab/Qwen3.8 Flash Next GSQ RCO, with DeepSeek AI model helping on the correctness of the algorithms.
