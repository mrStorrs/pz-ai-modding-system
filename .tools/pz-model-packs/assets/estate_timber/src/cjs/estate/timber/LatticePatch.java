package cjs.estate.timber;

import net.bytebuddy.jar.asm.*;
final class LatticePatch {
    static byte[] apply(byte[] bytes) {
        ClassReader reader = new ClassReader(bytes);
        ClassWriter writer = new ClassWriter(reader, 0);
        reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
            @Override public MethodVisitor visitMethod(int flags, String name, String descriptor, String signature, String[] exceptions) {
                MethodVisitor out = super.visitMethod(flags, name, descriptor, signature, exceptions);
                if (!name.equals("standing") || !descriptor.equals("(Lzombie/iso/sprite/IsoSprite;)Lviewpoint/world/TileMesh;")) return out;
                return new MethodVisitor(Opcodes.ASM9, out) {
                    @Override public void visitCode() {
                        super.visitCode();
                        Label fallback = new Label();
                        mv.visitVarInsn(Opcodes.ALOAD, 0);
                        mv.visitMethodInsn(Opcodes.INVOKESTATIC, "viewpoint/world/EstateLattice", "select", descriptor, false);
                        mv.visitInsn(Opcodes.DUP);
                        mv.visitJumpInsn(Opcodes.IFNULL, fallback);
                        mv.visitInsn(Opcodes.ARETURN);
                        mv.visitLabel(fallback);
                        mv.visitFrame(Opcodes.F_SAME1, 0, null, 1, new Object[]{"viewpoint/world/TileMesh"});
                        mv.visitInsn(Opcodes.POP);
                    }
                };
            }
        }, 0);
        return writer.toByteArray();
    }
}
