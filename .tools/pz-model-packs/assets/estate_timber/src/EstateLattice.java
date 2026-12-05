package viewpoint.world;

import zombie.iso.sprite.IsoSprite;
import zombie.tileDepth.TileGeometryManager;

final class EstateLattice {
    static TileMesh select(IsoSprite sprite) {
        int index;
        if ("robin_wallspecial01_0".equals(sprite.name)) index = 0;
        else if ("robin_wallspecial01_1".equals(sprite.name)) index = 1;
        else if ("robin_wallspecial01_2".equals(sprite.name)) index = 2;
        else return null;
        var manager = TileGeometryManager.getInstance();
        if (!manager.getModIDs().contains("cjsEstate393DModels")) return null;
        var shapes = manager.getGeometry("cjsEstate393DModels", "robin_wallspecial01", index, 0);
        if (shapes == null || shapes.isEmpty()) return null;
        MeshBuilder builder = new MeshBuilder();
        for (var shape : shapes) builder.add(shape);
        return builder.build();
    }
}
