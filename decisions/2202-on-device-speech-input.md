# 2202. Privilege-separated on-device speech input across platforms

## Status

proposed

## Context

`vapor tui` currently supports dictation only on macOS through Vapor for Mac's local recorder (`FluidAudio` on-device models). Windows WinRT free-text dictation requires Microsoft's cloud web service, Linux has no universal OS speech-to-text API, and Android's `SpeechRecognizer.createOnDeviceSpeechRecognizer` requires API 31+ and OEM/Google offline speech packs (leaving API 28–30 and non-GMS devices uncovered).

Running audio capture (`cpal`) inside `Profile::NoNetwork` also fails on Linux and Windows because Linux Landlock/seccomp blocks PipeWire/PulseAudio sockets (`$XDG_RUNTIME_DIR`, `SYS_socket`, `SYS_memfd_create`) and Windows LPAC blocks WASAPI/MMDevAPI microphone access.

## Decision

1. **Strictly on-device transcription everywhere (zero cloud audio):**
   - Vapor MUST transcribe speech strictly on the device on every platform and MUST NEVER stream microphone audio to Vapor servers or a third-party cloud recognition service.
2. **Privilege-separated capture and confined inference:**
   - On Windows and Linux (and as an optional offline fallback on Android), the **parent app or TUI owns microphone capture** (`cpal` over WASAPI/PipeWire/ALSA, keeping OS microphone permission attributed to the foreground app) and pipes raw 16 kHz mono PCM over `stdin` to a separate, SHA-256-verified local ASR worker (`whisper.cpp` or `sherpa-onnx`) running inside `Profile::ComputeOnly` (or `Profile::NoNetwork`) with zero audio, network, or host-filesystem access, returning transcript JSON lines on `stdout`.
3. **Platform recognizer selection (avoiding multi-engine bloat):**
   - **macOS and iOS:** Use Apple's OS-bundled `SpeechAnalyzer` / `SpeechTranscriber` on OS 26+ (or `FluidAudio` where installed), avoiding maintaining three overlapping Apple speech engines simultaneously.
   - **Android:** Use `SpeechRecognizer.createOnDeviceSpeechRecognizer` on API 31+ when `isOnDeviceRecognitionAvailable` is true, and fall back to the verified local quantized ASR worker on API 28–30 or devices without Google offline speech packs (never silently falling back to cloud `createSpeechRecognizer`).
   - **Windows and Linux:** Use the privilege-separated `cpal` parent + confined SHA-256-verified local ASR worker over the same local dictation protocol `vapor tui` already uses with Vapor for Mac.
4. **Uniform permissions, bounds, and undo semantics:**
   - Request microphone permission only on explicit user gesture, enforce the 2-minute segment cap, 64 KiB prompt cap, silence hallucination guard, and 1.5-second graceful drain without auto-sending, and preserve `compose.dictation.interleaved` and `compose.undo.native` across all platforms.

## Alternatives

- Run `cpal` audio capture inside `Profile::NoNetwork`. Rejected because Linux PipeWire/PulseAudio and Windows WASAPI require IPC/capability access that `NoNetwork` and LPAC intentionally deny.
- Fall back to cloud WinRT dictation on Windows or cloud `SpeechRecognizer` on Android. Rejected because it breaks Vapor's on-device audio privacy guarantee.
- Bundle a multi-hundred-megabyte ASR model inside the core `vapor` CLI archive. Rejected to keep CLI releases small; download on first opt-in with pinned SHA-256 verification.

## Consequences

- Memory-safety bugs in native ASR inference cannot exfiltrate audio or read host files because the worker has zero network and filesystem access.
- All five platforms share one on-device privacy guarantee and one interleaved dictation and undo contract.

### Open risks

- First-time dictation on Windows, Linux, and non-GMS Android devices requires downloading a SHA-256-verified on-device speech model before use.
- Over SSH or without a local microphone, `/voice` reports unavailability in one line and leaves keyboard input unchanged.
