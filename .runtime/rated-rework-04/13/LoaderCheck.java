import java.io.File;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

public final class LoaderCheck {
    private static Object field(Object object, String name) throws Exception {
        var field = object.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(object);
    }

    private static void require(boolean condition, String what) {
        if (!condition) throw new AssertionError(what);
    }

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]).toRealPath();
        Method parse = Class.forName("viewpoint.packs.PackManifest")
            .getDeclaredMethod("parse", List.class);
        parse.setAccessible(true);
        Object manifest = parse.invoke(null, Files.readAllLines(root.resolve("package.properties")));
        require(((List<?>) field(manifest, "errors")).isEmpty(), "manifest errors");
        var models = (Map<?, ?>) field(manifest, "models");
        var binds = (Map<?, ?>) field(manifest, "binds");
        String sprite = "shisan_rpd5_30";
        require(models.size() == 1 && binds.size() == 1 && binds.containsKey(sprite), "sprite binding");
        Method load = Class.forName("viewpoint.packs.PackLoads")
            .getDeclaredMethod("load", File.class, Path.class);
        load.setAccessible(true);
        Object data = load.invoke(null, root.resolve(models.get(sprite).toString()).toFile(), root);
        int[] indices = (int[]) field(data, "indices");
        float[] vertices = (float[]) field(data, "vertices");
        require(indices.length == 192 * 3, "triangle count");
        require((int) field(data, "artWidth") == 128 && (int) field(data, "artHeight") == 128, "atlas size");
        require(((byte[][]) field(data, "levels")).length == 4, "texture levels");
        for (int i = 0; i < vertices.length; i += 9) {
            for (int j = 0; j < 8; j++) require(Float.isFinite(vertices[i + j]), "finite vertex data");
            require(Math.abs(vertices[i]) < 1 && Math.abs(vertices[i + 2]) < 1
                    && vertices[i + 1] >= 0 && vertices[i + 1] < 2, "bounds or floor contact");
            require(vertices[i + 6] > 0 && vertices[i + 6] < 1
                    && vertices[i + 7] > 0 && vertices[i + 7] < 1, "atlas UV");
        }
        for (int i = 0; i < indices.length; i += 3) {
            int a = indices[i] * 9;
            int b = indices[i + 1] * 9;
            int c = indices[i + 2] * 9;
            float ux = vertices[b] - vertices[a];
            float uy = vertices[b + 1] - vertices[a + 1];
            float uz = vertices[b + 2] - vertices[a + 2];
            float vx = vertices[c] - vertices[a];
            float vy = vertices[c + 1] - vertices[a + 1];
            float vz = vertices[c + 2] - vertices[a + 2];
            float dot = (uy * vz - uz * vy) * vertices[a + 3]
                + (uz * vx - ux * vz) * vertices[a + 4]
                + (ux * vy - uy * vx) * vertices[a + 5];
            require(dot > 0, "nondegenerate triangle and outward normal");
        }
        System.out.println("Viewpoint manifest, 1 binding, OBJ/MTL/PNG, 192 triangles and four mip levels passed.");
    }
}
