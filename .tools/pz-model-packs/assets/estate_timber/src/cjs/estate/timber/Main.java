package cjs.estate.timber;

import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.security.ProtectionDomain;
import net.bytebuddy.jar.asm.*;

public final class Main {
    private static final String TARGET = "viewpoint/world/FloorGather";
    private static final String LAYER_ARGS = "(Lviewpoint/render/FloorArt$Builder;Lzombie/iso/IsoObject;Lzombie/iso/sprite/IsoSprite;Lzombie/iso/sprite/IsoSpriteInstance;Lzombie/core/textures/ColorInfo;Z[Z)V";

    public static void main(String[] args) throws Exception {
        var field = me.zed_0xff.zombie_buddy.Loader.class.getDeclaredField("g_instrumentation");
        field.setAccessible(true);
        install((Instrumentation) field.get(null));
    }

    private static boolean installed;

    public static synchronized void install(Instrumentation instrumentation) throws Exception {
        if (installed) return;
        var jar = java.nio.file.Path.of(Main.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        viewpoint.world.TimberFloor.prepare(jar);
        var transformer = new ClassFileTransformer() {
            @Override public byte[] transform(ClassLoader loader, String name, Class<?> type,
                    ProtectionDomain domain, byte[] bytes) {
                if ("viewpoint/packs/PackStates".equals(name)) return PowerPatch.apply(bytes);
                if ("viewpoint/world/TileMeshes".equals(name)) return LatticePatch.apply(bytes);
                return TARGET.equals(name) ? patch(bytes) : null;
            }
        };
        instrumentation.addTransformer(transformer, true);
        try {
            var targets = new java.util.ArrayList<Class<?>>(3);
            for (Class<?> type : instrumentation.getAllLoadedClasses()) {
                if (type.getName().equals("viewpoint.world.FloorGather") || type.getName().equals("viewpoint.world.TileMeshes") || type.getName().equals("viewpoint.packs.PackStates")) targets.add(type);
            }
            if (!targets.isEmpty()) instrumentation.retransformClasses(targets.toArray(Class<?>[]::new));
            installed = true;
        } catch (Exception | Error failure) {
            instrumentation.removeTransformer(transformer);
            throw failure;
        }
    }

    private static byte[] patch(byte[] bytes) {
        ClassReader reader = new ClassReader(bytes);
        ClassWriter writer = new ClassWriter(reader, 0);
        reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
            @Override public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] errors) {
                MethodVisitor output = super.visitMethod(access, name, descriptor, signature, errors);
                if (!name.equals("layer") || !descriptor.equals(LAYER_ARGS)) return output;
                return new MethodVisitor(Opcodes.ASM9, output) {
                    @Override public void visitCode() {
                        super.visitCode();
                        Label original = new Label();
                        mv.visitVarInsn(Opcodes.ALOAD, 3);
                        mv.visitJumpInsn(Opcodes.IFNULL, original);
                        mv.visitVarInsn(Opcodes.ALOAD, 1);
                        mv.visitVarInsn(Opcodes.ALOAD, 2);
                        mv.visitVarInsn(Opcodes.ALOAD, 3);
                        mv.visitMethodInsn(Opcodes.INVOKESTATIC, "viewpoint/world/TimberFloor", "render",
                            "(Lzombie/iso/IsoObject;Lzombie/iso/sprite/IsoSprite;Lzombie/iso/sprite/IsoSpriteInstance;)Z", false);
                        mv.visitJumpInsn(Opcodes.IFEQ, original);
                        mv.visitInsn(Opcodes.RETURN);
                        mv.visitLabel(original);
                        mv.visitFrame(Opcodes.F_SAME, 0, null, 0, null);
                    }
                };
            }
        }, 0);
        return writer.toByteArray();
    }
}
