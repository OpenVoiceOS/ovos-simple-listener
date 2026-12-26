# Bus messages
<!-- agent-hint
covers: the messages that the ovos-simple-listener command sends
source: ovos_simple_listener/__main__.py
generated: no
verify: python3 docs/check_examples.py
see: library.md, architecture.md
-->

This page lists the messages that the `ovos-simple-listener` command sends to the OVOS message bus.
The Python class `SimpleListener` sends no message.

## Messages

| Callback | Message | Data |
| :--- | :--- | :--- |
| `listen_callback` | `mycroft.audio.play_sound` | `{"uri": "smd/start_listening.wav"}` |
| `listen_callback` | `recognizer_loop:wakeword` | none |
| `listen_callback` | `ovos.listener.record.started` | none |
| `text_callback` | `ovos.utterance.handle` | `{"utterances": [text], "lang": lang}` |
| `error_callback` | `recognizer_loop:speech.recognition.unknown` | none |
| `end_listen_callback` | `ovos.listener.record.ended` | none |

The command sends the messages in this order:

1. The three messages of `listen_callback`, when the wake word is found.
2. After the capture and STT, the utterance message or the failure message.
3. `ovos.listener.record.ended`.

The record-ended message thus arrives after STT, not at the end of the capture.
See [issue 47](https://github.com/OpenVoiceOS/ovos-simple-listener/issues/47).

## Legacy topic names

`ovos-bus-client` also sends the legacy name of three of these topics while `websocket.emit_legacy` and `websocket.wire_legacy_twins` are true.
True is the default of both keys.
The environment variables `OVOS_BUS_EMIT_LEGACY` and `OVOS_BUS_WIRE_LEGACY_TWINS` override these keys.

| Topic | Legacy name |
| :--- | :--- |
| `ovos.utterance.handle` | `recognizer_loop:utterance` |
| `ovos.listener.record.started` | `recognizer_loop:record_begin` |
| `ovos.listener.record.ended` | `recognizer_loop:record_end` |

The command does not send `ovos.listener.wakeword` or `ovos.stt.failed`.
See [issue 46](https://github.com/OpenVoiceOS/ovos-simple-listener/issues/46).

## Start sound

The command asks for the sound `smd/start_listening.wav`.
`ovos-audio` ships its start sound as `snd/start_listening.wav`, so the request does not find that file.
With `ovos-audio`, no start sound plays unless you supply a file at the requested path, for example `~/.mycroft/smd/start_listening.wav`.
See [issue 51](https://github.com/OpenVoiceOS/ovos-simple-listener/issues/51).

## Requests that have no effect

The command subscribes to no message.
These requests to a listener therefore have no effect:

- A request to open the microphone, such as `mycroft.mic.listen`.
- A request to mute the microphone or to sleep.

When a skill asks you a question, say the wake word before your answer.

---

[← Prev](configuration.md) · [Home](index.md) · [Next →](library.md)
