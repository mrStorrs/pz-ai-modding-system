package viewpoint.world;

import zombie.iso.IsoObject;
import zombie.iso.IsoGridSquare;
import zombie.iso.sprite.IsoSprite;
import zombie.iso.sprite.IsoSpriteInstance;

public final class TimberFloor {
    private static volatile java.io.File[] assets;

    public static void prepare(java.nio.file.Path jarPath) throws java.io.IOException {
            var jar = jarPath.toRealPath();
            var models = jar.getParent().resolveSibling("models");
            var files = new java.io.File[6];
            for (int i = 0; i < files.length; i++) files[i] = models.resolve("robin_wallspecial01_" + (24+i) + ".obj").toFile().getCanonicalFile();
            assets = files;
    }

    static boolean render(IsoObject host, IsoSprite sprite, IsoSpriteInstance attachment) {
        if (attachment == null || sprite == null || sprite.name == null) return false;
        switch (sprite.name) {
            case "robin_wallspecial01_24", "robin_wallspecial01_25", "robin_wallspecial01_26",
                 "robin_wallspecial01_27", "robin_wallspecial01_28", "robin_wallspecial01_29":
                break;
            default:
                return false;
        }
        if (attachment.flip || attachment.scaleX != 1 || attachment.scaleY != 1
                || attachment.offX != 0 || attachment.offY != 0 || attachment.offZ != 0
                || attachment.alpha != 1 || attachment.targetAlpha != 1
                || attachment.tintr != 1 || attachment.tintg != 1 || attachment.tintb != 1
                || sprite.tintMod.r != 1 || sprite.tintMod.g != 1 || sprite.tintMod.b != 1
                || sprite.soffX != 0 || sprite.soffY != 0 || !FloorGather.BAKED.get()) return false;
        var binding = viewpoint.packs.ModelPacks.bind(sprite);
        int index = sprite.name.charAt(sprite.name.length() - 1) - '4';
        var files = assets;
        if (binding == null || files == null || !files[index].equals(binding.model.obj)) return false;
        IsoGridSquare square = host.getSquare();
        if (square == null) return false;
        int x = square.getX() & 7;
        int y = square.getY() & 7;
        return PackGather.part(sprite, x + 0.5f, y + 0.5f,
            square.getZ() * 2.4494896f + WorldMesher.rise(host), y * 8 + x);
    }
}
