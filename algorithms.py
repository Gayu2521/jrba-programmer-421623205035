import heapq

def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        elif sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item), preserving stability."""
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key=key)
    right = merge_sort(items[mid:], key=key)

    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        left_val = key(left[i]) if key else left[i]
        right_val = key(right[j]) if key else right[j]
        # <= ensures stability: equal elements from left stay before right
        if left_val <= right_val:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# AI-assisted (Gemini), checked by me
def find_duplicates(ids):
    """Return sorted list of duplicate ids in O(n) time."""
    seen = set()
    duplicates = set()
    for item_id in ids:
        if item_id in seen:
            duplicates.add(item_id)
        else:
            seen.add(item_id)
    return merge_sort(list(duplicates))


def top_k_heaviest(parcels, k):
    """Return ids of the k heaviest parcels, breaking ties by smaller id."""
    if k <= 0 or not parcels:
        return []
    # Sort by (-weight_kg, parcel_id) so heaviest comes first and smaller id wins ties
    sorted_parcels = merge_sort(parcels, key=lambda p: (-p[1], p[0]))
    return [p[0] for p in sorted_parcels[:k]]


def build_graph(rows):
    """Build an undirected weighted adjacency dictionary from (town_a, town_b, km)."""
    graph = {}
    for town_a, town_b, km in rows:
        distance = int(km)
        graph.setdefault(town_a, {})[town_b] = distance
        graph.setdefault(town_b, {})[town_a] = distance
    return graph


# AI-assisted (Gemini), checked by me
def shortest_route(graph, start, end):
    """Find shortest path using Dijkstra's algorithm and return (total_km, path)."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    pq = [(0, start, [start])]
    visited = {}

    while pq:
        curr_km, curr_town, path = heapq.heappop(pq)
        if curr_town in visited and visited[curr_town] <= curr_km:
            continue
        visited[curr_town] = curr_km

        if curr_town == end:
            return (curr_km, path)

        for neighbor, weight in graph.get(curr_town, {}).items():
            new_km = curr_km + weight
            if neighbor not in visited or new_km < visited[neighbor]:
                heapq.heappush(pq, (new_km, neighbor, path + [neighbor]))

    return (None, [])
