"""Use source grid cells in the same canonical orientation as authored meshes."""


def canonical_grid(props):
    position = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    cells = props.get("_GridCells", (position,))
    facing = props.get("Facing", "S")

    def rotate(pair):
        x, y = pair
        return {"S": (x, y), "E": (-y, x), "N": (-x, -y), "W": (y, -x)}.get(
            facing, (x, y)
        )

    return rotate(position), {rotate(pair) for pair in cells}
