package cjs.estate.timber;
import zombie.iso.IsoObject;
import zombie.iso.sprite.IsoSprite;

public final class EstatePower {
    public static boolean handles(IsoObject object) {
        IsoSprite sprite = object == null ? null : object.getSprite();
        if (sprite == null) return false;
        return "robin_furniture_light01_38".equals(sprite.name)
            || "robin_furniture_light01_39".equals(sprite.name);
    }
}
