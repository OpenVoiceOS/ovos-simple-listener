# Python library
<!-- agent-hint
covers: the SimpleListener constructor, its methods and the ListenerCallbacks hooks
source: ovos_simple_listener/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: architecture.md, configuration.md
-->

This page shows how to use `SimpleListener` and `ListenerCallbacks` in your own program.
The [README](../README.md) has the install line and a wake word example.

## Example without a wake word

```python
from ovos_simple_listener import ListenerCallbacks, SimpleListener


class MyCallbacks(ListenerCallbacks):
    @classmethod
    def listen_callback(cls):
        print("Listening")

    @classmethod
    def text_callback(cls, utterance, lang):
        print(lang, utterance)

    @classmethod
    def error_callback(cls, audio):
        print("STT gave no text")


listener = SimpleListener(callbacks=MyCallbacks())
listener.start()
listener.join()
```

This listener has no wake word, so speech alone starts a capture.
The [capture loop](architecture.md#start-of-a-capture) page gives the exact rule.

## Constructor

| Parameter | Default | Meaning |
| :--- | :--- | :--- |
| `wakeword` | `None` | A `HotWordEngine`. With `None`, VAD starts the capture |
| `mic` | `None` | A `Microphone`. With `None`, the configured plugin is created |
| `vad` | `None` | A `VADEngine`. With `None`, the configured plugin is created |
| `stt` | `None` | An `STT` plugin. With `None`, the configured plugin is created |
| `max_silence_seconds` | `1.5` | Continuous silence that ends a capture |
| `min_speech_seconds` | `1` | Capture time before silence can end it |
| `max_speech_seconds` | `8` | Capture time that always ends it |
| `callbacks` | `ListenerCallbacks()` | The object that receives the events |

The constructor does not create a wake word engine.
To make one from your configuration, use `OVOSWakeWordFactory.create_hotword(name)`.

## Methods and properties

| Name | Behavior |
| :--- | :--- |
| `run()` | Runs the capture loop in the calling thread |
| `start()` | Runs the loop in a daemon thread, as `threading.Thread` does |
| `stop()` | Ends the loop and stops the microphone |
| `lang` | The language of the STT plugin |

A daemon thread ends when the program ends, so keep the main thread alive after `start()`.

## Callbacks

| Method | Called when | Default action |
| :--- | :--- | :--- |
| `listen_callback()` | A capture starts | Writes a log line |
| `audio_callback(audio)` | A capture ends, before STT | Writes a log line |
| `text_callback(utterance, lang)` | STT returns text | Writes a log line |
| `error_callback(audio)` | STT returns no text or raises an error | Writes a log line |
| `end_listen_callback()` | After the text or error callback | Writes a log line |

`audio` is a `speech_recognition.AudioData` object.
The loop removes spaces and quote characters from both ends of `utterance`.

The loop calls each method on the object that you pass, so an override can also be an instance method.
An exception in a callback goes to the log, and the loop continues.
STT and the callbacks run in the loop thread, so the loop reads no audio until they return.

## Command callbacks

The command uses `OVOSCallbacks` from `ovos_simple_listener.__main__`, which sends [bus messages](bus-messages.md).
Its constructor accepts a bus client, and creates one when you pass none.
The bus client is a class attribute, so all instances share the most recent one.

---

[← Prev](bus-messages.md) · [Home](index.md) · [Next →](architecture.md)
