---
name: android-recovery
description: Inspect authorised Android APK/AAB artifacts, manifest, resources, DEX, native libraries and bundled databases.
---
# Android Recovery
1. Inventory and hash the APK/AAB; keep the original immutable.
2. Inspect archive entries and identify manifest, resources, DEX, native ABI libraries and bundled assets.
3. Check `reverse-anything doctor` for JADX and Apktool.
4. For an APK, only after explicit user approval, run `reverse-anything android-decompile --file <name.apk> --approve-decompile`. The command runs matching local tools on a staged copy and records hashes/logs.
5. Record exact tool versions, logs, exit codes, and output paths.
6. JADX produces decompiled Java-like output; Apktool produces decoded resources/manifest/Smali. Neither guarantees original Java/Kotlin source or original project structure.
7. Do not install, execute, patch, sign or bypass protections on the APK. AAB is detected but automated bundletool extraction is not implemented in this release.
