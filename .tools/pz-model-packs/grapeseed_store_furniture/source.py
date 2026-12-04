"""Exact Grapeseed store fixture and tabletop artwork and property signatures."""

from hashlib import sha256

SOURCE = {
    "location_gas_paperco_01_10": (
        (389, 133, 116, 122, 6, 128, 128, 256),
        "0ad7d0dec4ec40aca5ac170e52168a3f5b9abd027acbdeb8b12e21fd75fb445e",
        "1ab63993296e03eb96ecff0935cc46bd1ae1e542ea4ace06c184ba6f92c0727c",
    ),
    "location_gas_paperco_01_38": (
        (827, 118, 95, 101, 22, 149, 128, 256),
        "d12479659ce972f4ef9b1cd0d38398f85bd33ec42319658ac294bfc848400ff5",
        "37c19d0ef25b0623bc9a533d50c7788cfdd1b6d598f5dd71cbfa5cee69045dfc",
    ),
    "location_gas_paperco_01_39": (
        (258, 198, 118, 110, 2, 141, 128, 256),
        "6689c66bad43cff06d825799e3597861555ca9d4e7cb94382ed1eccd8d786ddb",
        "1970d6d056acd00f7a79370da626f1318112a0b535d8f6c33aba4cef970b4742",
    ),
    "location_gas_paperco_01_40": (
        (87, 453, 84, 181, 13, 58, 128, 256),
        "cb8e784ef2c05fc6d8c6d886158043c11015493c7dda02e60542f6903fd2e708",
        "ac662382745e15f14e38983e495cc5c1d9d88456183063dc703fb81b1a945e6e",
    ),
    "location_gas_paperco_01_41": (
        (699, 194, 99, 209, 29, 30, 128, 256),
        "f4e8051c9eec290470b8263ed5b41de8715096e38798acc451be41678f630fbd",
        "b72927da57c0542e900c193ae0b03d2a95aad8f878015cbff0f77227d5542579",
    ),
    "location_gas_paperco_01_46": (
        (369, 458, 78, 54, 26, 123, 128, 256),
        "78cdf74d315daa082bb5226465575baeb54b755e882dc36e1d8b0a9ac338e6fa",
        "7548ad3d420ad18ad010970d6a6a26e8a6c4c0460cf54f36291da14651f5d440",
    ),
    "location_gas_paperco_01_47": (
        (128, 330, 113, 116, 6, 137, 128, 256),
        "f0a370b3e4b9fc49aeb70bb15372355089ee18983d6290d3a3d9d93a3c8d3ee1",
        "37c19d0ef25b0623bc9a533d50c7788cfdd1b6d598f5dd71cbfa5cee69045dfc",
    ),
    "location_gas_paperco_01_56": (
        (593, 310, 97, 66, 15, 101, 128, 256),
        "95464ff0b0046f1106f51c050f83fff14026d9db678ccef4cdef3286eed489ef",
        "327b44a4da092662c612687da8a2704c732737e77202c17478293a0d7dc77bd4",
    ),
    "location_gas_paperco_01_57": (
        (484, 483, 69, 71, 19, 93, 128, 256),
        "c28c78fef09cd956b1e5139b2f07d4afe6362d899dd7d819266fa95cdae3358d",
        "327b44a4da092662c612687da8a2704c732737e77202c17478293a0d7dc77bd4",
    ),
    "location_gas_paperco_01_58": (
        (378, 198, 107, 66, 14, 106, 128, 256),
        "54e189ccca4bc27cbdaeabfc2dffdf049cc1082ddff43a6122ce71d9f8b31864",
        "327b44a4da092662c612687da8a2704c732737e77202c17478293a0d7dc77bd4",
    ),
    "location_gas_paperco_01_59": (
        (484, 389, 102, 92, 13, 89, 128, 256),
        "61486c7d707636cf643a4eb1e979296851dd68b25de5eee51a737a72b657d822",
        "327b44a4da092662c612687da8a2704c732737e77202c17478293a0d7dc77bd4",
    ),
    "location_gas_paperco_01_60": (
        (722, 118, 103, 74, 14, 109, 128, 256),
        "57784c2eba5b549e9c1815574046366f3791d6a40c971cfdd5af2c5999a8fab6",
        "327b44a4da092662c612687da8a2704c732737e77202c17478293a0d7dc77bd4",
    ),
}


def verify_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited Grapeseed artwork changed: {name}")


def crop_sampled_materials(mesh, textures):
    """Preserve texel centres when trimming the unused margins of projected artwork."""
    import math

    by_material = {}
    for i, (_, key, uv) in enumerate(mesh.faces):
        by_material.setdefault(key, []).append((i, uv))
    for key, faces in by_material.items():
        image = textures[key]
        w, h = image.size
        pixels = [(u*(w-1),v*(h-1)) for _, uv in faces for u,v in uv]
        xs, ys = zip(*pixels)
        left, top = max(0,math.floor(min(xs))-2), max(0,math.floor(min(ys))-2)
        right, bottom = min(w,math.ceil(max(xs))+3), min(h,math.ceil(max(ys))+3)
        textures[key] = image.crop((left,top,right,bottom))
        for i, uv in faces:
            points = mesh.faces[i][0]
            mesh.faces[i] = points, key, [((u*(w-1)-left)/(right-left-1),
                                          (v*(h-1)-top)/(bottom-top-1)) for u,v in uv]
