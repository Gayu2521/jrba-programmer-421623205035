# Algorithm Complexity Analysis

| Function | Time Complexity | Space Complexity | Reason |
| :--- | :--- | :--- | :--- |
| `binary_search` | $O(\log n)$ | $O(1)$ | Halves the remaining search range on every iteration using only three index variables. |
| `merge_sort` | $O(n \log n)$ | $O(n)$ | Splits the list into $\log n$ levels and merges $n$ elements per level into newly allocated lists. |
| `find_duplicates` | $O(n + d \log d)$ (or $O(n)$ average) | $O(n)$ | Scans the list once using hash sets for $O(1)$ average lookups, then sorts the $d$ duplicate IDs. |
| `top_k_heaviest` | $O(n \log n)$ | $O(n)$ | Sorts all $n$ parcel tuples via merge sort before slicing the first $k$ items. |
| `shortest_route` | $O((V + E) \log V)$ | $O(V)$ | Uses a binary min-heap (`heapq`) to relax each of the $E$ edges and visit up to $V$ towns. |
