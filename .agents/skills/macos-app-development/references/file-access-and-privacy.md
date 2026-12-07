# macOS File Access and Privacy

- Determine which executable accesses each protected resource. Inspect target
  capabilities, signed entitlements, and required usage strings. Keep App Sandbox
  permissions, system privacy consent, and hardened runtime exceptions distinct.
  Request access at the relevant action and handle denial or revocation in the
  feature that depends on it.
  [Configuring the macOS App Sandbox](https://developer.apple.com/documentation/xcode/configuring-the-macos-app-sandbox/),
  [Protected resources](https://developer.apple.com/documentation/bundleresources/protected-resources),
  [Hardened Runtime](https://developer.apple.com/documentation/security/hardened-runtime).
- Use system open and save panels or SwiftUI file import and export for user-chosen
  paths. Grant read-only access when sufficient. For a URL delivered by an AppKit
  open or save panel, or by dropping a file on the Dock icon, macOS starts
  security-scoped access. Call `stopAccessingSecurityScopedResource()` when the
  operation finishes. Follow the specific picker API's contract for other URLs.
  When a sandboxed app needs to
  reopen a user-selected file across launches, use the appropriate security-scoped
  bookmark, resolve it, and hold access for the duration of the operation. Balance
  each successful `startAccessingSecurityScopedResource()` with
  `stopAccessingSecurityScopedResource()`. Refresh a stale bookmark after successful
  resolution when possible. Offer reselection when the source becomes inaccessible.
  [Accessing files from the macOS App Sandbox](https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox),
  [Resolving bookmark data](https://developer.apple.com/documentation/foundation/url/init%28resolvingbookmarkdata%3Aoptions%3Arelativeto%3Abookmarkdataisstale%3A%29-3ic6f).
- Use the app's container for application-owned state in a sandboxed app and the
  Keychain for credentials. If the distribution channel or sandbox settings change,
  exercise upgrades from a prior build and check access to existing app data and
  credentials. Avoid exposing credentials and sensitive paths in diagnostics.
  [Keychain Services](https://developer.apple.com/documentation/security/keychain-services),
  [Distribution-signed code for macOS](https://developer.apple.com/documentation/xcode/creating-distribution-signed-code-for-the-mac/).

Test protected access with the identity and entitlements of the relevant build.
Exercise first use, cancellation, and recovery after access is removed. For
persistent file permissions, also test reopening the file after quitting and
relaunching the app.
