# macOS Testing and Distribution

## Verify on the Mac

- Use the project's schemes, test plans, and supported destinations. Test model,
  persistence, and recovery logic with Swift Testing or XCTest as the project
  uses them. Use XCTest and XCUIAutomation for repeatable user flows. Exercise
  Finder, the Dock, menu bar extras, and system dialogs interactively where the
  test harness lacks coverage.
  [Xcode testing](https://developer.apple.com/documentation/xcode/testing).
- Verify the affected flows on the minimum supported macOS version and current
  supported releases as relevant to the change. Record the OS, architecture, build
  configuration, and signing context used. If shipping a universal app, check the
  architecture slices of the shipped executables and bundled helpers, and exercise
  native launch on each supported CPU family.
  [Building a universal macOS binary](https://developer.apple.com/documentation/apple-silicon/building-a-universal-macos-binary).
- Investigate launch, responsiveness, memory, or idle CPU regressions with a
  repeatable scenario on a representative Mac. Use Instruments to locate the cost
  and compare measurements under the same conditions after changes.
  [Improving your app's performance](https://developer.apple.com/documentation/xcode/improving-your-app-s-performance).

## Prepare the chosen release channel

- **Mac App Store.** Archive and validate the distribution configuration with
  App Sandbox enabled. Check the signed app and each executable's capabilities,
  and verify privacy disclosures and manifests where required. Check the approved
  beta or submission path in App Store Connect.
  [Preparing your app for distribution](https://developer.apple.com/documentation/xcode/preparing-your-app-for-distribution),
  [Privacy manifest files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files),
  [Distributing software on macOS](https://developer.apple.com/macos/distribution/).
- **Direct distribution.** Sign the app and nested code for Developer ID and use
  the appropriate installer identity if shipping a package. Enable Hardened
  Runtime as required, use a secure timestamp, and inspect entitlements in the
  exported artifact. Notarization uploads the software to Apple. When authorized,
  submit the distribution container with Xcode or `notarytool`, verify acceptance,
  review the log, and staple the ticket to the supported artifact. For a ZIP,
  staple the contents that support stapling before creating the final ZIP.
  [Packaging Mac software for distribution](https://developer.apple.com/documentation/xcode/packaging-mac-software-for-distribution),
  [Customizing the notarization workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).

Test the actual exported artifact. For a direct release, download it through the
intended delivery path and verify Gatekeeper, install, and first launch on a clean
representative Mac. If updating existing installations, verify the upgrade and
preservation of user data. Report local archive, export, notarization or App Store
processing, and installed-app checks according to the results observed.
