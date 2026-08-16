# OpenClaw Local Transcription

Private, local transcription for OpenClaw voice notes and audio/video files using `faster-whisper`.

The CLI prints only the transcript to stdout by default, so it can be used directly as an OpenClaw `tools.media.audio` CLI model. Audio stays on the machine; no transcription API key is required.

## Requirements

- Python 3.10+
- FFmpeg available on the host
- enough disk space for the Whisper model
- optional NVIDIA GPU support through the matching CTranslate2 runtime

## Install

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

Download the model once during an intentional setup step:

```bash
openclaw-local-transcription sample.m4a --model small --allow-download
```

After the model is cached, omit `--allow-download` to keep runtime fully local:

```bash
openclaw-local-transcription sample.m4a
```

Machine-readable output with timestamps:

```bash
openclaw-local-transcription sample.m4a --json
```

## OpenClaw configuration

Use the absolute path to the installed console script:

```json5
{
  tools: {
    media: {
      audio: {
        enabled: true,
        maxBytes: 20971520,
        models: [
          {
            type: "cli",
            command: "/absolute/path/openclaw-local-transcription/.venv/bin/openclaw-local-transcription",
            args: ["--model", "small", "{{MediaPath}}"],
            timeoutSeconds: 180
          }
        ]
      }
    }
  }
}
```

OpenClaw injects the transcript into the incoming message before the agent responds. The `{{MediaPath}}` placeholder is replaced with the downloaded local attachment path.

## CPU and GPU settings

The defaults are tuned for CPU use: `--device cpu --compute-type int8 --cpu-threads 4`. Override them in the OpenClaw `args` array when a different configuration is appropriate.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use a fake Whisper model and do not download weights.

## Privacy boundary

Local transcription removes the external STT request, but OpenClaw still stores and processes inbound attachments according to its own media and retention configuration. See [SECURITY.md](SECURITY.md).

## License

MIT
