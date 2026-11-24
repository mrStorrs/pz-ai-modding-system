import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;

public final class PzContinueMods {
    public static void main(String[] args) {
        try {
            Path userData = Path.of(args[0]);
            Path defaultFile = userData.resolve("mods/default.txt");
            Path saveFile = args.length == 2 ? Path.of(args[1]) : continueModsFile(userData);
            System.exit(compare(defaultFile, saveFile));
        } catch (IOException | ReflectiveOperationException | LinkageError error) {
            System.err.println("Could not check Continue mod lists: " + error);
            System.exit(2);
        }
    }

    private static Path continueModsFile(Path userData) throws IOException {
        Path pointer = userData.resolve("latestSave.ini");
        List<String> lines = Files.readAllLines(pointer);
        if (lines.size() < 2 || !pathComponent(lines.get(0)) || !pathComponent(lines.get(1))) {
            throw new IOException("Expected a save name and mode in " + pointer);
        }
        return userData.resolve("Saves").resolve(lines.get(1)).resolve(lines.get(0)).resolve("mods.txt");
    }

    private static boolean pathComponent(String value) {
        return !value.isBlank() && !value.equals(".") && !value.equals("..")
            && value.indexOf('/') < 0 && value.indexOf('\\') < 0 && value.indexOf(0) < 0;
    }

    private static int compare(Path defaultFile, Path saveFile) throws IOException, ReflectiveOperationException {
        // The installed javac can be older than the game's bundled runtime.
        Class<?> modsType = Class.forName("zombie.modding.ActiveMods");
        Class<?> parserType = Class.forName("zombie.modding.ActiveModsFile");
        var constructor = modsType.getConstructor(String.class);
        Object defaults = constructor.newInstance("default");
        Object save = constructor.newInstance("currentGame");
        Object parser = parserType.getConstructor().newInstance();
        var read = parserType.getMethod("read", String.class, modsType);
        if (!Files.isRegularFile(defaultFile) || !(boolean) read.invoke(parser, defaultFile.toString(), defaults)) {
            throw new IOException("Game parser could not read " + defaultFile);
        }
        if (!Files.isRegularFile(saveFile) || !(boolean) read.invoke(parser, saveFile.toString(), save)) {
            throw new IOException("Game parser could not read " + saveFile);
        }

        modsType.getMethod("setLoadedMods", modsType).invoke(null, defaults);
        boolean reload = (boolean) modsType.getMethod("requiresResetLua", modsType).invoke(null, save);
        var getMods = modsType.getMethod("getMods");
        List<?> defaultMods = (List<?>) getMods.invoke(defaults);
        List<?> saveMods = (List<?>) getMods.invoke(save);
        System.out.printf("Main menu (%d mods): %s%n", defaultMods.size(), defaultFile);
        System.out.printf("Save (%d mods): %s%n", saveMods.size(), saveFile);
        System.out.printf("requiresResetLua=%s%n", reload);
        if (reload) {
            printDifferences(defaultMods, saveMods);
        }
        return reload ? 10 : 0;
    }

    private static void printDifferences(List<?> defaults, List<?> save) {
        var defaultIds = new HashSet<>(defaults);
        var saveIds = new HashSet<>(save);
        for (Object mod : defaults) {
            if (!saveIds.contains(mod)) System.out.println("Only in main menu: " + mod);
        }
        for (Object mod : save) {
            if (!defaultIds.contains(mod)) System.out.println("Only in save: " + mod);
        }

        var defaultShared = defaults.stream().filter(saveIds::contains).toList();
        var saveShared = save.stream().filter(defaultIds::contains).toList();
        if (!defaultShared.equals(saveShared)) {
            System.out.println("Order differs among shared mods:");
            for (int i = 0; i < Math.max(defaultShared.size(), saveShared.size()); i++) {
                Object main = i < defaultShared.size() ? defaultShared.get(i) : "(none)";
                Object saved = i < saveShared.size() ? saveShared.get(i) : "(none)";
                if (!main.equals(saved)) {
                    System.out.printf("  %d. Main menu: %s | Save: %s%n", i + 1, main, saved);
                }
            }
        }
    }
}
