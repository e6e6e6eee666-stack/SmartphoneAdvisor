from pathlib import Path
import os

root = Path(os.environ["ANDROID_PROJECT_DIR"])
gradle = root / "app/build.gradle.kts"
text = gradle.read_text(encoding="utf-8")
if "import java.util.Base64" not in text:
    text = "import java.util.Base64\\n" + text
text = text.replace("java.util.Base64.getDecoder()", "Base64.getDecoder()")

old = '''    buildFeatures { compose = true }
'''
new = '''    buildTypes {
        getByName("debug") {
            applicationIdSuffix = ".preview"
        }
    }

    buildFeatures { compose = true }
'''
if old in text:
    text = text.replace(old, new, 1)
elif new not in text:
    raise SystemExit("Could not find buildFeatures anchor for preview package suffix")

signing = '''

// Stable debug signing is supplied through the repository Actions secret.
// It is intentionally separate from the production/release signing key.
val stableDebugKeyStoreBase64 = System.getenv("DEBUG_KEYSTORE_BASE64")
if (!stableDebugKeyStoreBase64.isNullOrBlank()) {
    val stableDebugKeyStore = layout.buildDirectory.file("signing/debug.keystore").get().asFile
    stableDebugKeyStore.parentFile.mkdirs()
    stableDebugKeyStore.writeBytes(Base64.getDecoder().decode(stableDebugKeyStoreBase64))
    android.signingConfigs.getByName("debug").apply {
        storeFile = stableDebugKeyStore
        storePassword = "android"
        keyAlias = "androiddebugkey"
        keyPassword = "android"
        storeType = "JKS"
    }
}
'''
if "val stableDebugKeyStoreBase64" not in text:
    text = text.replace("\ndependencies {", signing + "\ndependencies {", 1)
gradle.write_text(text, encoding="utf-8")

label = root / "app/src/debug/res/values/strings.xml"
label.parent.mkdir(parents=True, exist_ok=True)
label.write_text('''<resources>\n    <string name="app_name">スマホ選び診断 0.05.48検証版</string>\n</resources>\n''', encoding="utf-8")
print("Prepared isolated preview package and optional stable debug signing.")
