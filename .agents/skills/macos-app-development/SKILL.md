---
name: macos-app-development
description: Design, develop, review, test, and maintain native macOS applications with Apple APIs and Human Interface Guidelines. Use for SwiftUI or AppKit Mac apps, windows and commands, document editing, menu bar utilities, sandboxed file access, login items, and Mac App Store or Developer ID release readiness. For Mac Catalyst, use this guidance for Mac-specific behavior and verify APIs against the Catalyst target.
metadata:
  version: "1.0.1"
  last-verified: "2026-12-07T20:33:16Z"
---

# macOS App Development

## Establish the platform context

Inspect the project's targets and schemes, minimum macOS version, Xcode and SDK,
Swift language mode, supported CPU architectures, capabilities, and distribution
channel. Identify the main interaction model: a windowed app, a document-based
app, or a menu bar utility. For a multiplatform project, identify the Mac target
and any shared code affected by the change.

Start with [Apple's macOS resources](https://developer.apple.com/macos/resources/)
and the [macOS release notes](https://developer.apple.com/documentation/macos-release-notes).
Check the availability, deprecations, and capability requirements of the exact API
or overload against the target and installed SDK. Check Mac Catalyst availability
separately where applicable. Keep the project's deployment minimum unless the
request changes it. Use local Xcode documentation if online sources are unavailable
and record any API choices that still need confirmation.

## Choose the relevant guidance

- For windows, menus, toolbars, keyboard interaction, or accessibility, read
  [design and accessibility](references/design-and-accessibility.md).
- For scenes, state ownership, documents, menu bar lifecycle, or login items,
  read [app structure and lifecycle](references/app-structure-and-lifecycle.md).
- For access to user files, protected resources, entitlements, or sensitive
  storage, read [file access and privacy](references/file-access-and-privacy.md).
- For verification, performance, signing, or release readiness, read
  [testing and distribution](references/testing-and-distribution.md).

For new interfaces, start with SwiftUI scenes and system controls where they fit.
Build on existing AppKit code and bridge a specific control or window behavior
when needed. Define who owns app, window, and document state before wiring actions
that can run with a different window focused or with every window closed.

## Verify the requested behavior

Run the project's relevant checks and exercise the affected entry points on a Mac.
Include the failure and recovery paths that apply, such as a denied permission,
an unreachable file, or a cancelled save. For window-sensitive commands, switch
between two windows and check behavior without an active window. For a menu bar
app, exercise launch, Settings, quit, and relaunch from the installed app.

Use the requested macOS version and architecture when specified. If the required
host, toolchain, credentials, or signed artifact is unavailable, complete the
review or checks that can run and name the evidence still needed. Report changes
or findings, platform assumptions, relevant Apple sources, and the checks run.
Distinguish source review, builds, automated tests, interactive Mac behavior, and
validation of the exported release artifact. Submit or publish only when the user
authorizes that step.
