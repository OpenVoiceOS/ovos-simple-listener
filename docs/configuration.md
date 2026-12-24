# Configuration
<!-- agent-hint
covers: the configuration keys of the command, plugin choice and STT plugin limits
source: ovos_simple_listener/__main__.py, ovos_simple_listener/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md, architecture.md
-->

This page shows how to select the plugins of the `ovos-simple-listener` command.
It also lists the limits that come with that choice.

## Example

Put your settings in `~/.config/mycroft/mycroft.conf`.
These values are the defaults of `ovos-config`, so you can omit each key that you do not change.

```json
{
  "listener": {
    "wake_word": "hey_mycroft",
    "microphone": {"module": "ovos-microphone-plugin-alsa"},
    "VAD": {"module": "ovos-vad-plugin-silero"}
  },
  "stt": {"module": "ovos-stt-plugin-server"},
  "hotwords": {
    "hey_mycroft": {"module": "ovos-ww-plugin-precise-onnx"}
  }
}
```

## Keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `listener.wake_word` | `hey_mycroft` | Name of the `hotwords` entry that the command loads |
| `listener.microphone.module` | `ovos-microphone-plugin-alsa` | Microphone plugin |
| `listener.VAD.module` | `ovos-vad-plugin-silero` | VAD plugin |
| `stt.module` | `ovos-stt-plugin-server` | STT plugin |
| `hotwords.hey_mycroft.module` | `ovos-ww-plugin-precise-onnx` | Wake word plugin of the `hey_mycroft` entry |

The `ovos-plugin-manager` factories load the plugins:

- Settings of a microphone or VAD plugin go under `listener.microphone.<module>` or `listener.VAD.<module>`.
- Settings of an STT plugin go under `stt.<module>`.
- A microphone or VAD plugin block can name a `fallback_module`. A `hotwords` entry can name a `fallback_ww`.
- The listener loads no fallback STT plugin.

The language of each utterance message is the language of the STT plugin.
It comes from `stt.<module>.lang`, then `stt.lang`, then the top-level `lang`.

## STT servers

With no `url` or `urls` key under `stt.ovos-stt-plugin-server`, that plugin sends each recorded command to a public STT server.
Set `url` to use your own server.

## STT plugin limits

The listener gives the STT plugin a `speech_recognition.AudioData` object.
This class is not the `AudioData` class of `ovos-plugin-manager`, and it has no `get_np_float32` method.
A plugin that calls this method fails on each command, and the listener reports an STT failure.
`ovos-stt-plugin-onnx-asr` calls it, and so do the 0.4.1 prereleases of `ovos-stt-plugin-fasterwhisper`.
The default `ovos-stt-plugin-server` reads the audio with `get_wav_data`, which the object has.

## Fixed values

The command reads no timing keys.
It uses the constructor defaults of [`SimpleListener`](library.md#constructor).
Keys such as `listener.recording_timeout`, `listener.continuous_listen`, `listener.hybrid_listen` and `listener.mute_during_output` have no effect.
To use other timing values, write a [Python program](library.md).

## Message bus

The command connects to the bus that the `websocket` section of the configuration names.

---

[← Prev](index.md) · [Home](index.md) · [Next →](bus-messages.md)
