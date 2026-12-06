"""Forward-fit the shared rack dimensions across the four source canvases."""

from build import FRAME, NAMES, oriented, piece, references, source_fit


def refit():
    art = references()
    params = FRAME.copy()

    def score():
        pieces = [piece(half, params) for half in range(2)]
        return sum(
            source_fit.score(oriented(pieces, index), *art[name])["fit"]
            for index, name in enumerate(NAMES)
        )

    print("Initial mean fit", score() / 4, flush=True)
    best = source_fit.fit(
        score,
        params,
        (
            "outer",
            "base_back",
            "base_front",
            "top_back",
            "top_front",
            "height",
            "base_height",
        ),
        step=0.025,
        rounds=2,
    )
    print("Fitted mean", best / 4)
    print(params)


if __name__ == "__main__":
    refit()
