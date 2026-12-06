import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

public final class VerifyViewpoint {
    private static Object field(Object value, String name) throws Exception {
        Field field = value.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(value);
    }

    private static void check(boolean condition, String description) {
        if (!condition) {
            throw new AssertionError(description);
        }
    }

    public static void main(String[] args) throws Exception {
        Path directory = Path.of(args[0]).toRealPath();
        String sprite = "shisan_resident_52";
        Method parse = Class.forName("viewpoint.packs.PackManifest").getDeclaredMethod("parse", List.class);
        parse.setAccessible(true);
        Object pack = parse.invoke(null, Files.readAllLines(directory.resolve("package.properties")));
        check(((List<?>) field(pack, "errors")).isEmpty(), "manifest errors");
        Map<?, ?> models = (Map<?, ?>) field(pack, "models");
        Map<?, ?> binds = (Map<?, ?>) field(pack, "binds");
        check(models.equals(Map.of(sprite, sprite + ".obj")), "one model");
        check(binds.size() == 1 && binds.containsKey(sprite), "one sprite binding");

        Method load = Class.forName("viewpoint.packs.PackLoads").getDeclaredMethod("load", File.class, Path.class);
        load.setAccessible(true);
        Object data = load.invoke(null, directory.resolve(sprite + ".obj").toFile(), directory);
        float[] vertices = (float[]) field(data, "vertices");
        int[] indices = (int[]) field(data, "indices");
        check(indices.length == 384 * 3, "triangle count");
        check((int) field(data, "artWidth") == 256 && (int) field(data, "artHeight") == 256, "atlas dimensions");
        for (int i = 0; i < vertices.length; i += 9) {
            for (int j = 0; j < 8; j++) {
                check(Float.isFinite(vertices[i + j]), "finite loader vertex");
            }
            check(Math.abs(vertices[i]) < 0.7 && Math.abs(vertices[i + 2]) < 0.7
                && vertices[i + 1] >= 0 && vertices[i + 1] < 2, "loader bounds");
            check(vertices[i + 6] > 0 && vertices[i + 6] < 1
                && vertices[i + 7] > 0 && vertices[i + 7] < 1, "loader UV");
        }
        for (int i = 0; i < indices.length; i += 3) {
            int a = indices[i] * 9;
            int b = indices[i + 1] * 9;
            int c = indices[i + 2] * 9;
            float x = vertices[b] - vertices[a];
            float y = vertices[b + 1] - vertices[a + 1];
            float z = vertices[b + 2] - vertices[a + 2];
            float xx = vertices[c] - vertices[a];
            float yy = vertices[c + 1] - vertices[a + 1];
            float zz = vertices[c + 2] - vertices[a + 2];
            float dot = (y * zz - z * yy) * vertices[a + 3]
                + (z * xx - x * zz) * vertices[a + 4]
                + (x * yy - y * xx) * vertices[a + 5];
            check(dot > 0, "loader triangle winding and normals");
        }
        System.out.printf("Viewpoint loaded 1 binding, %d triangles, and a 256 x 256 atlas%n", indices.length / 3);
    }
}
