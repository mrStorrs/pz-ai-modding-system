import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;

public final class ModelGeometryExport {
    static Object field(Object value, String name) throws Exception {
        Field f=value.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(value);
    }
    static String quote(String s) { return "\""+s.replace("\\","\\\\").replace("\"","\\\"")+"\""; }
    public static void main(String[] args) throws Exception {
        Class<?> file=Class.forName("zombie.tileDepth.TileGeometryFile");
        Object parsed=file.getConstructor().newInstance();
        Method parse=file.getDeclaredMethod("parseFile",String.class);parse.setAccessible(true);
        parse.invoke(parsed,Files.readString(Path.of(args[0])));
        Class<?> builder=Class.forName("viewpoint.world.MeshBuilder");
        Method add=builder.getDeclaredMethod("add",Class.forName("zombie.tileDepth.TileGeometryFile$Geometry"));add.setAccessible(true);
        Method build=builder.getDeclaredMethod("build");build.setAccessible(true);
        List<String> records=new ArrayList<>(),errors=new ArrayList<>();
        for (Object sheet:(List<?>)field(parsed,"tilesets")) for (Object tile:(List<?>)field(sheet,"tiles")) {
            String name=field(sheet,"name")+"_"+((int)field(tile,"col")+8*(int)field(tile,"row"));
            List<?> geometry=(List<?>)field(tile,"geometry");
            if(geometry.isEmpty()) continue;
            Object mesh=builder.getConstructor().newInstance();
            try {
                for(Object shape:geometry) add.invoke(mesh,shape);
                Object result=build.invoke(mesh);
                float[] values=(float[])field(result,"data");
                if(values.length==0)continue;
                StringJoiner numbers=new StringJoiner(",");
                for(float f:values) { if(!Float.isFinite(f))throw new IllegalArgumentException("non-finite geometry"); numbers.add(Float.toString(f)); }
                records.add(quote(name)+":["+numbers+"]");
            } catch(InvocationTargetException e) {
                errors.add(quote(name+": "+e.getCause().toString()));
            }
        }
        Files.writeString(Path.of(args[1]),"{\"meshes\":{"+String.join(",",records)+"},\"errors\":["+String.join(",",errors)+"]}\n");
        System.out.println(args[0]+": "+records.size()+" native meshes; "+errors.size()+" conversion errors");
    }
}
