import java.io.File;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Set;

public final class TableAudit {
    private static Object field(Object object, String name) throws Exception {
        Field field = object.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(object);
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]).toRealPath();
        Method parse = Class.forName("viewpoint.packs.PackManifest")
            .getDeclaredMethod("parse", List.class);
        parse.setAccessible(true);
        Object manifest = parse.invoke(null, Files.readAllLines(root.resolve("package.properties")));
        require(((List<?>) field(manifest, "errors")).isEmpty(), "manifest errors");
        Map<?, ?> models = (Map<?, ?>) field(manifest, "models");
        Map<?, ?> binds = (Map<?, ?>) field(manifest, "binds");
        Set<String> expected = Set.of("zhb9_41", "zhb9_42", "zhb9_43", "zhb9_44");
        require(models.keySet().equals(expected) && binds.keySet().equals(expected), "model coverage");
        Method load = Class.forName("viewpoint.packs.PackLoads")
            .getDeclaredMethod("load", File.class, Path.class);
        load.setAccessible(true);

        for (String sprite : expected.stream().sorted().toList()) {
            Object mesh = load.invoke(null, root.resolve(models.get(sprite).toString()).toFile(), root);
            float[] vertices = (float[]) field(mesh, "vertices");
            int[] indices = (int[]) field(mesh, "indices");
            require(indices.length == 324 && indices.length % 3 == 0, sprite + " triangle count");
            require(vertices.length % 9 == 0, sprite + " invalid vertex stride");
            float minZ = Float.POSITIVE_INFINITY;
            for (int vi = 0; vi < vertices.length; vi += 9) {
                for (int offset = 0; offset < 8; offset++) {
                    require(Float.isFinite(vertices[vi + offset]), sprite + " nonfinite vertex");
                }
                require(Math.abs(vertices[vi]) < 0.65 && Math.abs(vertices[vi + 2]) < 0.65,
                    sprite + " tile footprint");
                minZ = Math.min(minZ, vertices[vi + 1]);
                require(vertices[vi + 1] >= 0 && vertices[vi + 1] < 1.2, sprite + " floor or height");
                require(vertices[vi + 6] > 0 && vertices[vi + 6] < 1
                    && vertices[vi + 7] > 0 && vertices[vi + 7] < 1, sprite + " atlas UVs");
            }
            require(minZ == 0, sprite + " feet do not meet the floor");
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
                float dot = (y*zz - z*yy)*vertices[a + 3]
                    + (z*xx - x*zz)*vertices[a + 4] + (x*yy - y*xx)*vertices[a + 5];
                require(dot > 0, sprite + " degenerate triangle or reversed normal");
            }
            require((int) field(mesh, "artWidth") == 256 && (int) field(mesh, "artHeight") == 128,
                sprite + " atlas dimensions");
            require(((byte[][]) field(mesh, "levels")).length == 4, sprite + " mip levels");
            System.out.printf("%s %d triangles, 256 x 128, four mip levels%n", sprite, indices.length / 3);
        }
    }
}
