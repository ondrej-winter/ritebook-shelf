# macOS App Structure and Lifecycle

## Scenes, commands, and state

- Use `WindowGroup` for windows that can have multiple instances, `Window` for a
  single supplementary window, and `Settings` for application preferences in a
  SwiftUI app. Check availability of the scene and opening action at the app's
  minimum macOS version.
  [WindowGroup](https://developer.apple.com/documentation/swiftui/windowgroup),
  [Window](https://developer.apple.com/documentation/swiftui/window),
  [Settings](https://developer.apple.com/documentation/swiftui/settings).
- Keep shared services at app scope and selection, editor, and navigation state
  with the owning window or document. Bind commands to the active editor using
  SwiftUI focused values or AppKit's responder chain. Check enablement and target
  selection after switching windows and closing the last one.
  [FocusedValues](https://developer.apple.com/documentation/swiftui/focusedvalues),
  [NSResponder](https://developer.apple.com/documentation/appkit/nsresponder).
- Treat window close, app reopen, and quit as separate events. Define what happens
  on launch and reopen with no windows, and what should be restored after quit.
  Restore stable identifiers and handle missing records or documents. Keep file
  and network operations off the UI path where appropriate, and scope their results
  to the owning window or service so late completions cannot update stale views.
  [NSApplicationDelegate](https://developer.apple.com/documentation/appkit/nsapplicationdelegate),
  [AppKit state restoration](https://developer.apple.com/documentation/AppKit/restoring-your-app-s-state-with-appkit).

## User-owned documents

Use SwiftUI `DocumentGroup` or AppKit `NSDocument` when the product should open
and edit user-owned files with standard document behavior. Follow the document
model's read, write, and change-tracking hooks. Check document type registration
and Finder Open With where relevant. Verify that new and existing documents open,
edits reach the right file, undo and save work, and closing with unsaved edits
preserves the user's choices. Exercise malformed or read-only files where relevant.
[DocumentGroup](https://developer.apple.com/documentation/swiftui/documentgroup),
[NSDocument](https://developer.apple.com/documentation/appkit/nsdocument).

## Menu bar and login items

`MenuBarExtra` is available on macOS 13 and later. Choose its menu or window
presentation based on the interaction. For an older supported target, evaluate
`NSStatusItem`. For a menu bar-only utility, use `LSUIElement` if the intended
behavior is to omit the Dock and app switcher icon. Removing the extra can
terminate an app that appears only in the menu bar. Verify persistence and quit
behavior. Use `SettingsLink` on macOS 14 and later when a SwiftUI extra needs to
open the app's Settings scene. Verify that Settings comes to the front.
[MenuBarExtra](https://developer.apple.com/documentation/swiftui/menubarextra),
[NSStatusItem](https://developer.apple.com/documentation/appkit/nsstatusitem),
[SettingsLink](https://developer.apple.com/documentation/swiftui/settingslink).

Use `SMAppService` on macOS 13 and later for an explicit launch-at-login option
or a bundled helper when the app needs one. Read its status and account for
approval in System Settings, disabled registration, and registration errors.
Verify the resulting state after relaunch or login when the feature depends on it.
[SMAppService](https://developer.apple.com/documentation/servicemanagement/smappservice).
