import java.io.File;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

class LoadCheck {
    static Object field(Object value, String name) throws Exception {
        var f = value.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(value);
    }

    static void check(boolean valid, String message) {
        if (!valid) throw new AssertionError(message);
    }

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]).toRealPath();
        String sprite = "shisan_resident_20";
        Method parse = Class.forName("viewpoint.packs.PackManifest")
            .getDeclaredMethod("parse", List.class);
        parse.setAccessible(true);
        Object pack = parse.invoke(null, Files.readAllLines(root.resolve("package.properties")));
        check(((List<?>) field(pack, "errors")).isEmpty(), "manifest errors");
        var models = (Map<?, ?>) field(pack, "models");
        var binds = (Map<?, ?>) field(pack, "binds");
        check(models.size() == 1 && binds.size() == 1 && binds.containsKey(sprite), "binding coverage");

        Method load = Class.forName("viewpoint.packs.PackLoads")
            .getDeclaredMethod("load", File.class, Path.class);
        load.setAccessible(true);
        Object data = load.invoke(null, root.resolve(models.get(sprite).toString()).toFile(), root);
        float[] vertices = (float[]) field(data, "vertices");
        int[] indices = (int[]) field(data, "indices");
        int width = (int) field(data, "artWidth");
        int height = (int) field(data, "artHeight");
        check(width == 512 && height == 128, "texture size");
        check(indices.length > 0 && indices.length % 3 == 0 && indices.length / 3 < 3832, "triangle budget");
        for (int i = 0; i < vertices.length; i += 9) {
            for (int j = 0; j < 8; j++) check(Float.isFinite(vertices[i + j]), "finite vertex");
            for (int j = 6; j < 8; j++) check(vertices[i + j] > 0 && vertices[i + j] < 1, "UV bounds");
            check(vertices[i + 1] >= 0 && vertices[i + 1] < .8, "native Z bounds");
        }
        for (int i = 0; i < indices.length; i += 3) {
            int a = indices[i] * 9, b = indices[i + 1] * 9, c = indices[i + 2] * 9;
            float x = vertices[b] - vertices[a], y = vertices[b + 1] - vertices[a + 1], z = vertices[b + 2] - vertices[a + 2];
            float xx = vertices[c] - vertices[a], yy = vertices[c + 1] - vertices[a + 1], zz = vertices[c + 2] - vertices[a + 2];
            float dot = (y * zz - z * yy) * vertices[a + 3]
                      + (z * xx - x * zz) * vertices[a + 4]
                      + (x * yy - y * xx) * vertices[a + 5];
            check(dot > 0, "native winding and triangle area");
        }
        System.out.printf("Viewpoint parsed one binding and loaded %,d triangles with a %d × %d texture.%n",
                          indices.length / 3, width, height);
    }
}
