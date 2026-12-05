package viewpoint.world;

import zombie.iso.sprite.IsoSprite;
import zombie.tileDepth.TileGeometryManager;

final class EstateLattice {
    static TileMesh select(IsoSprite sprite) {
        int index;
        String sheet = "robin_wallspecial01";
        if ("robin_wallspecial01_0".equals(sprite.name)) index = 0;
        else if ("robin_wallspecial01_1".equals(sprite.name)) index = 1;
        else if ("robin_wallspecial01_2".equals(sprite.name)) index = 2;
        else {
            sheet = "robin_furniture02";
            if ("robin_furniture02_59".equals(sprite.name)) index = 59;
            else if ("robin_furniture02_60".equals(sprite.name)) index = 60;
            else if ("robin_furniture02_61".equals(sprite.name)) index = 61;
            else return null;
        }
        var manager = TileGeometryManager.getInstance();
        if (!manager.getModIDs().contains("cjsEstate393DModels")) return null;
        var shapes = manager.getGeometry("cjsEstate393DModels", sheet, index % 8, index / 8);
        if (shapes == null || shapes.isEmpty()) return null;
        MeshBuilder builder = new MeshBuilder();
        for (var shape : shapes) builder.add(shape);
        TileMesh mesh = builder.build();
        if (index < 59) return mesh;
        float[] vertices = mesh.data;
        float inset = index == 61 ? 1.0f : 2.0f;
        // The end faces project just outside the original frame artwork.
        for (int i = 0; i < vertices.length; i += 8) {
            if (Math.abs(vertices[i + 5]) > 0.99f) vertices[i + 3] -= inset;
        }
        return new TileMesh(vertices);
    }
}
