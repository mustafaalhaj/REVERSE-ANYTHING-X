---
name: ios-macos-analysis
description: Assess authorised IPA and macOS app bundles, metadata, assets, frameworks, symbols and Mach-O evidence.
---
# iOS and macOS Analysis
Inspect archive contents, Info.plist, resources, embedded frameworks, architectures, symbols and metadata without launching the app. Check installed tools such as `plutil`, `otool`, and `codesign`; do not assume they are present. Do not bypass FairPlay, encryption, signing, authentication, device protections or access controls. Swift/Objective-C native decompilation is approximate. This release provides inventory and analysis guidance, not an integrated native decompiler.
