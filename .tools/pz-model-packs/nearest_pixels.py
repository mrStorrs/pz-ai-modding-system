"""Exact nearest source pixels for bounded offline texture fields."""


def _line_argmins(costs, weight):
    centers, starts = [], []
    for q, value in enumerate(costs):
        if value is None:
            continue
        while centers:
            p = centers[-1]
            split = (value + weight * q * q - costs[p] - weight * p * p) / (
                2 * weight * (q - p)
            )
            if split > starts[-1]:
                break
            centers.pop()
            starts.pop()
        if not centers:
            split = float("-inf")
        centers.append(q)
        starts.append(split)
    if not centers:
        return [None] * len(costs)
    result, cursor = [], 0
    for x in range(len(costs)):
        while cursor + 1 < len(centers) and starts[cursor + 1] < x:
            cursor += 1
        result.append(centers[cursor])
    return result


def nearest_pixels(samples, width, height):
    """Return row-major nearest coordinates, preserving first-sample tie priority."""
    if width <= 0 or height <= 0 or not samples:
        raise ValueError("Nearest-pixel field requires positive dimensions and seeds")
    seeds = [[None] * width for _ in range(height)]
    for index, (x, y) in enumerate(samples):
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Nearest-pixel seed lies outside the field")
        if seeds[y][x] is None:
            seeds[y][x] = index
    # Seed priority breaks squared-distance ties without changing distance order.
    weight = len(samples) + 1
    scores, labels = [], []
    for row in seeds:
        winners = _line_argmins(row, weight)
        scores.append(
            [
                None if p is None else row[p] + weight * (x - p) ** 2
                for x, p in enumerate(winners)
            ]
        )
        labels.append([None if p is None else row[p] for p in winners])
    result = [None] * (width * height)
    for x in range(width):
        winners = _line_argmins([row[x] for row in scores], weight)
        for y, p in enumerate(winners):
            result[y * width + x] = samples[labels[p][x]]
    return result
