# ovos-simple-listener
<!-- agent-hint
covers: what the listener does, install, the command, one Python example, the page table
source: ovos_simple_listener/__init__.py, ovos_simple_listener/__main__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`ovos-simple-listener` is a small voice listener for [OpenVoiceOS](https://openvoiceos.org) (OVOS).
It waits for a wake word, records the command and sends the audio to a speech-to-text (STT) plugin.
You can run it as a command on the OVOS message bus, or import it in a Python program.

## Install

```bash
uv pip install --prerelease=allow ovos-simple-listener ovos-microphone-plugin-alsa ovos-vad-plugin-silero ovos-ww-plugin-precise-onnx ovos-stt-plugin-server
```

`--prerelease=allow` is necessary because these pages describe a prerelease, and the stable release does not install with `ovos-bus-client` 2.x.

The package itself has no audio plugin among its dependencies.
The command above also installs the plugins that the default OVOS configuration names.
They are for the microphone, voice activity detection (VAD), the wake word and STT.

`ovos-microphone-plugin-alsa` works on Linux only.
Its install builds `pyalsaaudio` from source, so the system needs a C compiler and the ALSA development headers.
On Debian and Ubuntu, the headers are in `libasound2-dev`.

## Run

```bash
ovos-simple-listener
```

The command reads `~/.config/mycroft/mycroft.conf` and connects to the OVOS message bus.
It takes no command-line options.
With the default configuration, say "hey mycroft" and then your command.
The listener sends the text as an `ovos.utterance.handle` message.

Do not run it together with `ovos-dinkum-listener` on one microphone, because each listener sends the command.

## Use from Python

```python
from ovos_plugin_manager.wakewords import OVOSWakeWordFactory
from ovos_simple_listener import ListenerCallbacks, SimpleListener


class PrintCallbacks(ListenerCallbacks):
    @classmethod
    def text_callback(cls, utterance, lang):
        print(lang, utterance)


listener = SimpleListener(
    wakeword=OVOSWakeWordFactory.create_hotword("hey_mycroft"),
    callbacks=PrintCallbacks(),
)
listener.run()
```

The listener creates the microphone, VAD and STT plugins from your configuration.
This example prints the language and the text of each command.

## Scope

The listener has one wake word at a time.
It has no audio transformer plugins, continuous listening, hybrid listening, recording mode or sleep mode.
The command sends bus messages, but it does not listen for any.
For a listener with more functions, use [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener).

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | All pages in reading order |
| [Configuration](docs/configuration.md) | Configuration keys, plugin choice and the audio object for STT plugins |
| [Bus messages](docs/bus-messages.md) | The messages that the command sends |
| [Python library](docs/library.md) | `SimpleListener` parameters and callbacks |
| [Capture loop](docs/architecture.md) | The states and the timing rules |
| [OVOS technical manual: speech service](https://openvoiceos.github.io/beta-technical-manual/speech-service/) | The place of a listener in OVOS |

## Projects that use this library

- [hivemind-audio-binary-protocol](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol) runs one listener for each client that streams audio.
- [HiveMind-voice-relay](https://github.com/JarbasHiveMind/HiveMind-voice-relay) is a HiveMind satellite built on `SimpleListener`.

## Credits

The listener uses the plugin interfaces of [OpenVoiceOS](https://openvoiceos.org) and [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

## License

Apache 2.0. See [LICENSE](LICENSE).
