# 2600. Windows desktop app uses WinUI 3, minimal C ABI, and versioned launcher updates

## Status

proposed

## Context

Decision 0500 requires each Vapor surface to consume shared data from `vapor-ui` and draw with its own native toolkit. The platform inventory requests desktop, tray, file picker, appearance, preview, and app-core library coverage on Windows x86-64 and ARM64, and Windows already has runtime evidence for WebView2 embedding.

Windows differs from macOS and Linux in three ways that affect delivery. First, WinUI 3 has no built-in system tray control and requires Win32 notification-area calls. Second, UWP appearance events fail in Win32 windows without a CoreWindow, while Windows App SDK `ThemeSettings` tracks light, dark, and high-contrast changes reliably. Third, NTFS prevents overwriting or deleting a running executable, and in-place rename races with antivirus scanners and unprivileged NTFS directory junctions. Maintaining a third-party `uniffi-bindgen-cs` fork alongside `vapor-app-core`'s existing minimal C ABI (`ffi.rs`) would also add unnecessary FFI churn across `uniffi` upgrades.

## Decision

Build the Windows desktop app with WinUI 3 (Windows App SDK) in C# over the shared Rust `vapor-app-core` library compiled as a dynamic library (`cdylib`) for `x86_64-pc-windows-msvc` and `aarch64-pc-windows-msvc`. Bind C# directly to `vapor-app-core`'s minimal C ABI (`[LibraryImport]`) rather than maintaining a separate `uniffi-bindgen-cs` generator, and keep `vapor-ui`'s C# output strictly to static design tokens while `vapor-app-core` computes all layout, emphasis, and `ViewNode` projection logic.

Implement the system tray with Win32 `Shell_NotifyIconW` calls on a hidden message window and recover the icon on `TaskbarCreated` broadcasts after shell restarts. Read system light, dark, and high-contrast state through `Microsoft.UI.System.ThemeSettings.CreateForWindowId` and switch tray glyphs for high contrast.

Sign all Windows executables and installers with Azure Trusted Signing and RFC 3161 timestamps. Ship an unpackaged installer (WiX MSI or Inno Setup) and a `winget` manifest as the primary distribution so the desktop app and local daemon share per-user AppData folders without MSIX filesystem virtualization. An MSIX package for the Microsoft Store may follow as a secondary distribution whose updates are managed by the Store.

For direct self-updates of Windows binaries, verify the signed release manifest and artifact digest first, open staging and target directories with `FILE_FLAG_OPEN_REPARSE_POINT` and refuse `FILE_ATTRIBUTE_REPARSE_POINT` junctions, hold an exclusive `LockFileEx` lock, unpack into a content-addressed versioned directory (`versions/<ver>/`), and switch via an immutable launcher shim pointer (never overwriting or POSIX-renaming mapped executables in place). Never self-update installs managed by `winget` or the Microsoft Store.

## Alternatives

- Maintain a pinned `uniffi-bindgen-cs` fork for C# bindings. Rejected because it trails upstream `uniffi` releases and duplicates `vapor-app-core`'s existing C ABI.
- Implement in-place `FileRenameInfoEx` POSIX rename on mapped executables. Rejected because AV/EDR locks and interrupted two-step swaps are harder to recover than an immutable launcher shim pointing at `versions/<ver>/`.
- Write the Windows UI directly in Rust against WinRT projections, or build a WebView2 shell. Rejected because XAML/accessibility tooling lags in Rust and a WebView2 shell violates decision 0500.

## Consequences

- `vapor-app-core` gains a `cdylib` target for Windows x86-64 and ARM64 sharing the minimal C ABI, and `vapor-ui` emits static C# tokens checked in CI.
- Direct Windows installs update cleanly via immutable versioned directories with zero in-place binary locking races, while `winget` and Store installs remain notify-only.

### Open risks

- Initial direct Windows releases signed with Azure Trusted Signing can still trigger SmartScreen warnings until the publisher identity builds reputation.
