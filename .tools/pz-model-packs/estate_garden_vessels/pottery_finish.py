"""Carry a source-observed ceramic finish around a round vessel."""


def wrap_vessel(mesh, cx, cy, project):
    def sample(point):
        x, y, z = point
        depth = min(0, (x - cx) + (y - cy))
        return project((x - depth, y - depth, z))

    mesh.faces = [
        (points, "vessel_finish", [sample(point) for point in points])
        for points, _, _ in mesh.faces
    ]
    return mesh
