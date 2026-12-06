"""Fit the visible four-tile assembly at the fixed source projection."""

from build import SOUTH, WEST, assembly, assembly_fit, source_fit


def solve(first, initial, west):
    names = [f"zhb8_{i}" for i in range(first, first + 4)]
    params = dict(initial)
    constraints = {
        "start": (-0.45, 0.30),
        "end": (2.65, 3.44),
        "back": (-0.5, -0.40),
        "front": (0.40, 0.50),
        "rail": (0.78, 0.94),
        "work": (0.58, 0.80),
        "wing": (0.19, 0.38),
        "work_front": (0.12, 0.47),
        "shelf_front": (0.065, 0.30),
        "overhang": (0, 0.12),
    }

    def objective():
        if any(not lo <= params[k] <= hi for k, (lo, hi) in constraints.items()):
            return 0
        if (
            params["work"] > params["rail"] - 0.075
            or params["work_front"] < params["shelf_front"] + 0.05
        ):
            return 0
        scores = assembly_fit(*assembly(names, west, params))
        return scores["silhouette_iou"] + scores["fit"] * 0.7

    print(
        first,
        source_fit.fit(objective, params, tuple(constraints), step=0.032, rounds=5),
        flush=True,
    )
    print(params, flush=True)


if __name__ == "__main__":
    solve(3, SOUTH, False)
    solve(7, WEST, True)
