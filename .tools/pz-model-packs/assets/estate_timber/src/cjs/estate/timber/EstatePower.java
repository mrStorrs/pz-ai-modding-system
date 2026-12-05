package cjs.estate.timber;
import zombie.iso.IsoObject;
import zombie.iso.sprite.IsoSprite;

public final class EstatePower {
    public static boolean handles(IsoObject object) {
        IsoSprite sprite = object == null ? null : object.getSprite();
        if (sprite == null) return false;
        return "robin_furniture_light01_42".equals(sprite.name) || "robin_furniture_light01_43".equals(sprite.name) || "robin_furniture_light01_44".equals(sprite.name) || "robin_furniture_light01_45".equals(sprite.name) || "robin_furniture_light01_36".equals(sprite.name) || "robin_furniture_light01_37".equals(sprite.name) || "robin_furniture_light01_34".equals(sprite.name) || "robin_furniture_light01_35".equals(sprite.name) || "robin_furniture_light01_32".equals(sprite.name) || "robin_furniture_light01_33".equals(sprite.name) || "robin_furniture_light01_6".equals(sprite.name) || "robin_furniture_light01_7".equals(sprite.name) || "robin_furniture_light01_4".equals(sprite.name) || "robin_furniture_light01_5".equals(sprite.name) || "robin_furniture_light01_28".equals(sprite.name) || "robin_furniture_light01_31".equals(sprite.name) ||
                "robin_furniture_light01_24".equals(sprite.name) ||
                "robin_furniture_light01_25".equals(sprite.name) ||
                "robin_furniture_light01_26".equals(sprite.name) ||
                "robin_furniture_light01_27".equals(sprite.name) ||
                "robin_furniture_light01_22".equals(sprite.name) ||
                "robin_furniture_light01_23".equals(sprite.name) ||
                "robin_furniture_light01_16".equals(sprite.name) ||
                "robin_furniture_light01_17".equals(sprite.name) ||
                "robin_furniture_light01_18".equals(sprite.name) ||
                "robin_furniture_light01_19".equals(sprite.name) ||
                "robin_furniture_light01_20".equals(sprite.name) ||
                "robin_furniture_light01_21".equals(sprite.name) ||
                "robin_furniture_light01_8".equals(sprite.name)
            || "robin_furniture_light01_9".equals(sprite.name)
            || "robin_furniture_light01_10".equals(sprite.name)
            || "robin_furniture_light01_11".equals(sprite.name)
            || "robin_furniture_light01_0".equals(sprite.name)
            || "robin_furniture_light01_2".equals(sprite.name)
            || "robin_furniture_light01_12".equals(sprite.name)
            || "robin_furniture_light01_14".equals(sprite.name)
            || "robin_furniture_light01_38".equals(sprite.name)
            || "robin_furniture_light01_39".equals(sprite.name);
    }
}
