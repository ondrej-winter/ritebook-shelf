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
  operation finishes.
- For a security-scoped URL from SwiftUI's
  [fileImporter](https://developer.apple.com/documentation/swiftui/view/fileimporter%28ispresented%3Aallowedcontenttypes%3Aoncompletion%3A%29),
  call `startAccessingSecurityScopedResource()` before reading or bookmarking
  it. Keep access through the last asynchronous read. Balance each successful
  start with `stopAccessingSecurityScopedResource()` on success, error or
  cancellation. Offer reselection if access fails.
- To reopen the file across launches, create and resolve a bookmark with
  `.withSecurityScope`. Refresh stored data when resolution reports a stale
  bookmark. Explicitly start and balance access to the resolved URL as above.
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
