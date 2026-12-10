# 2101. Attach from the device and preview from the session’s host

## Status

proposed

## Context

A phone can contribute a new photo to a prompt and display a file a session created on a desktop. The two files start on different devices. The platform matrix tracks the attachment picker, system sharing and previews independently.

## Decision

The mobile attachment menu opens the platform’s photo library, camera or file picker in that order. The desktop picker includes the file providers available to the person. Canceling a picker or declining camera access keeps the draft and other attachment choices available.

Sharing opens a draft for review. Preserve existing text and attachments when adding the selection. Keep the draft recoverable if a share extension closes before Vapor opens. Sending remains an explicit action. A shared link enters the existing saved-link flow on the chosen desktop host.

Keep the platform’s lasting read permission when it offers one. If a provider gives Vapor temporary bytes, stage the selected item privately before that permission expires. Save the draft reference only after the bytes are recoverable. [Apple file representations](https://developer.apple.com/documentation/foundation/nsitemprovider/loadfilerepresentation%28fortypeidentifier%3Acompletionhandler%3A%29) and [Android document permissions](https://developer.android.com/training/data-storage/shared/documents-files#persist-permissions).

The session reader uses the same file chip for a provider’s Markdown link, file URL or recognized path. Keep the filename visible when shortening a longer path. A tap or keyboard activation opens a read-only sheet. Closing it returns focus to the same chip. For an external HTTPS image or media reference, keep the original URL and fetch it only when the person opens it. Saving its link does not import the media.

Start with code and text, images, audio and video. The host reports the verified content type and size. The sheet should explain when the file has moved, the host is offline, the format is unsupported, or access has ended. PDF, CSV, spreadsheet and word-processing previews use the same reference and sheet as their readers become available.

For a file held by another host, require an existing workspace permission for that session or a deliberate selection of the file. A path printed by a provider confers no permission. The device receives a display name and a reference scoped to that host, session and file. Recheck permission when serving bytes, including requests for media ranges. Changing the file or revoking the pairing invalidates the old reference. A preview leaves the original file in place. Import into the file library remains a separate choice.

## Alternatives

Transferring absolute paths would expose host directories and would leave the phone guessing which host should open them. Importing every preview would keep a second copy of files the person only wanted to read.

## Consequences

Exercise all three mobile picker choices and cancellation on a simulator or emulator. Record whether camera capture used a configured simulator camera or physical hardware. Share text, a link, a photo and a file into an existing draft. Reopen the attachment after the original provider URL expires. Open a local code file, an external HTTPS image and an image held by the paired host. Dismiss each sheet and verify the reader’s position. Repeat after disconnecting, replacing the file and revoking the pairing.
