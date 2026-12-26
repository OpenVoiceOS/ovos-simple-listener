# Capture loop
<!-- agent-hint
covers: the two states, the start and end rules of a capture, and error handling
source: ovos_simple_listener/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: library.md, configuration.md
-->

This page explains when `SimpleListener` starts and ends a capture, and what goes to STT.
The loop is in `ovos_simple_listener/__init__.py`.

## States

```mermaid
stateDiagram-v2
    [*] --> WAITING_WAKEWORD
    WAITING_WAKEWORD --> IN_COMMAND: wake word, or speech without a wake word engine
    IN_COMMAND --> WAITING_WAKEWORD: end of capture, then STT and callbacks
```

The loop reads one chunk of audio from the microphone plugin at a time.

| State | Value |
| :--- | :--- |
| `WAITING_WAKEWORD` | `0` |
| `IN_COMMAND` | `2` |

## Start of a capture

With a wake word engine, the loop gives each chunk to `wakeword.update()`.
The capture starts when `wakeword.found_wake_word()` returns true.

Without a wake word engine, the loop counts chunks that VAD does not mark as silence.
A silent chunk sets the counter to zero.
Each other chunk adds `mic.chunk_size / mic.sample_rate` to the counter.
The capture starts when the counter reaches 0.5.

`chunk_size` is a number of bytes, so the counter is not a time in seconds.
For 16-bit mono audio, the counter grows twice as fast as the audio.
With chunks of 4096 bytes at 16000 Hz, two chunks start a capture, which is 0.256 seconds of audio.

The counter keeps its value through a capture.
After a capture, if the next chunk is not silent, it starts the next capture at once.
See [issue 50](https://github.com/OpenVoiceOS/ovos-simple-listener/issues/50).

## End of a capture

The capture ends when one of these conditions is true:

- The silence is `max_silence_seconds` or longer, and `min_speech_seconds` passed since the start.
- `max_speech_seconds` passed since the start.

The loop measures these times with the clock of the computer.

## Audio that goes to STT

The buffer starts with the chunk that started the capture, and the listener keeps no earlier audio.
It holds each chunk after that, silence included.
At the end, the loop puts the buffer in a `speech_recognition.AudioData` object.
It then calls `audio_callback`, `stt.transcribe`, and `text_callback` or `error_callback`.
The text is the first result of `stt.transcribe`.
Last, the loop returns to `WAITING_WAKEWORD` and calls `end_listen_callback`.

## Errors

| Error | Result |
| :--- | :--- |
| `stt.transcribe` raises | The error goes to the log, and `error_callback` runs |
| A callback raises | The error goes to the log, and the loop continues |
| Another error in the loop | A `DEBUG` log line, and the loop continues |
| `KeyboardInterrupt` that reaches the loop | The loop ends |

`ovos-microphone-plugin-alsa` catches every exception while it waits for audio, `KeyboardInterrupt` included.
With that plugin, Ctrl+C can have no effect.
To stop the command, send `SIGTERM` to its process.
See [issue 35](https://github.com/OpenVoiceOS/ovos-microphone-plugin-alsa/issues/35).

If the listener runs but never reacts, set the log level to `DEBUG` to see the errors of the loop.

---

[← Prev](library.md) · [Home](index.md)
