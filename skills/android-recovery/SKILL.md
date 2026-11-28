---
name: android-recovery
description: Inspect authorised Android APK artifacts with REVERSE ANYTHING X, JADX and Apktool.
---
# Android APK Analysis

1. Inventory and hash the APK; keep the original immutable.
2. Review package metadata, manifest, resources, DEX and native ABI libraries.
3. Run `reverse-anything doctor` to check JADX and Apktool availability.
4. Only after explicit user approval, run `reverse-anything deep-analyze --file <name.apk> --approve`.
5. Review the separate JADX and Apktool outputs, logs, exit codes and tool versions.
6. JADX produces Java-like decompiled representations; Apktool decodes resources, manifest and Smali. Neither guarantees original Java/Kotlin source or original project structure.
7. AAB analysis is not implemented. Do not execute, patch, sign or bypass protections on the APK.
