package cjs.estate.timber;
import net.bytebuddy.jar.asm.*;

public final class PowerPatch {
    public static byte[] apply(byte[] bytes) {
        ClassReader reader = new ClassReader(bytes);
        ClassWriter writer = new ClassWriter(reader, 0);
        int[] matched = {0};
        reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
            @Override public MethodVisitor visitMethod(int access, String name, String desc, String sig, String[] errors) {
                MethodVisitor output = super.visitMethod(access, name, desc, sig, errors);
                if (!desc.equals("(Lzombie/iso/IsoObject;)Z") || !(name.equals("capable") || name.equals("lit"))) return output;
                matched[0]++;
                return new MethodVisitor(Opcodes.ASM9, output) {
                    @Override public void visitCode() {
                        super.visitCode();
                        Label original = new Label();
                        mv.visitVarInsn(Opcodes.ALOAD, 0);
                        mv.visitMethodInsn(Opcodes.INVOKESTATIC, "cjs/estate/timber/EstatePower", "handles", desc, false);
                        mv.visitJumpInsn(Opcodes.IFEQ, original);
                        if (name.equals("lit")) {
                            mv.visitVarInsn(Opcodes.ALOAD, 0);
                            mv.visitMethodInsn(Opcodes.INVOKEVIRTUAL, "zombie/iso/IsoObject", "shouldShowOnOverlay", "()Z", false);
                        } else mv.visitInsn(Opcodes.ICONST_1);
                        mv.visitInsn(Opcodes.IRETURN);
                        mv.visitLabel(original);
                        mv.visitFrame(Opcodes.F_SAME, 0, null, 0, null);
                    }
                };
            }
        }, 0);
        if (matched[0] != 2) throw new IllegalStateException("Unexpected PackStates methods");
        return writer.toByteArray();
    }
}
