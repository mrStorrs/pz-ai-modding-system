import java.io.File;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

public final class ConverterAudit {
    static Object field(Object value, String name) throws Exception {
        var field = value.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return field.get(value);
    }

    static void require(boolean valid, String message) {
        if (!valid) throw new AssertionError(message);
    }

    public static void main(String[] args) throws Exception {
        Path root = Path.of(args[0]).toRealPath();
        Method parse = Class.forName("viewpoint.packs.PackManifest").getDeclaredMethod("parse", List.class);
        parse.setAccessible(true);
        Object manifest = parse.invoke(null, Files.readAllLines(root.resolve("package.properties")));
        require(((List<?>) field(manifest, "errors")).isEmpty(), "manifest errors");
        Map<?, ?> models = (Map<?, ?>) field(manifest, "models");
        Map<?, ?> binds = (Map<?, ?>) field(manifest, "binds");
        require(models.size() == 6 && binds.keySet().equals(models.keySet()), "sprite coverage");
        Method load = Class.forName("viewpoint.packs.PackLoads").getDeclaredMethod("load", File.class, Path.class);
        load.setAccessible(true);
        for (int sprite = 110; sprite <= 115; sprite++) {
            String name = "shisan_rpd7_" + sprite;
            Object data = load.invoke(null, root.resolve((String) models.get(name)).toFile(), root);
            float[] vertices = (float[]) field(data, "vertices");
            int[] indices = (int[]) field(data, "indices");
            int width = (int) field(data, "artWidth");
            int height = (int) field(data, "artHeight");
            require(width == 512 && height <= 512, name + " texture budget");
            require(((byte[][]) field(data, "levels")).length == 4, name + " mip levels");
            require(indices.length > 0 && indices.length % 3 == 0 && indices.length <= 2000, name + " mesh budget");
            for (int i = 0; i < vertices.length; i += 9) {
                for (int j = 0; j < 8; j++) require(Float.isFinite(vertices[i+j]), name + " finite vertices");
                require(Math.abs(vertices[i]) < .6 && Math.abs(vertices[i+2]) < .6
                    && vertices[i+1] >= 0 && vertices[i+1] < 2, name + " bounds");
                for (int j = 6; j < 8; j++) require(vertices[i+j] > 0 && vertices[i+j] < 1, name + " UV range");
            }
            for (int i = 0; i < indices.length; i += 3) {
                int a = indices[i]*9, b = indices[i+1]*9, c = indices[i+2]*9;
                float x = vertices[b]-vertices[a], y = vertices[b+1]-vertices[a+1], z = vertices[b+2]-vertices[a+2];
                float xx = vertices[c]-vertices[a], yy = vertices[c+1]-vertices[a+1], zz = vertices[c+2]-vertices[a+2];
                float dot = (y*zz-z*yy)*vertices[a+3] + (z*xx-x*zz)*vertices[a+4] + (x*yy-y*xx)*vertices[a+5];
                require(dot > 0, name + " degenerate or reversed triangle");
            }
            System.out.printf("%s loaded, %d triangles, %dx%d RGBA%n", name, indices.length/3, width, height);
        }
    }
}
