# macOS Design and Accessibility

## Windows and commands

- Use standard window controls and system toolbars. Set a minimum usable window
  size and check resizing, fullscreen, and window movement across displays when
  they affect the task. Use sidebars for stable navigation and inspectors for
  contextual details. Use a sheet for a decision scoped to its parent window.
  [Designing for macOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos),
  [Windows](https://developer.apple.com/design/human-interface-guidelines/windows),
  [Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars).
- Put discoverable commands in the app's menu bar. Preserve familiar shortcuts
  for actions such as Open, Save, and Undo. Keep toolbar, menu, and keyboard
  actions consistent. Enable document or selection actions only when their target
  exists. Offer context menus as shortcuts to actions people can find elsewhere.
  [The menu bar](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar),
  [Keyboards](https://developer.apple.com/design/human-interface-guidelines/keyboards).
- Use a menu bar extra for a compact status or frequent action. Give it a clear
  accessible name and make preferences and quit discoverable when people rely on
  the extra as the app's primary interface.
  [The menu bar](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar).

## Accessibility and localization

Use standard controls and semantic colors. Give custom controls meaningful labels,
values, and actions. Check visible focus, logical tab order, keyboard-only use,
and VoiceOver reading and operation. Test both appearances and increased contrast
where relevant. Convey selection, failures, and status through more than color.
Exercise Settings, dialogs, and menu bar controls as part of the task flow.
[Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility),
[Accessibility Inspector](https://developer.apple.com/documentation/accessibility/accessibility-inspector).

When adding localized copy, check the narrowest supported window with long menu,
toolbar, and control labels. Use system locale-aware formatting for data such as
dates and numbers.
