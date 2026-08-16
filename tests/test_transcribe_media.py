import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import transcribe_media


class FakeModel:
    def transcribe(self, path, **kwargs):
        segments = [
            SimpleNamespace(start=0.0, end=1.25, text=" Hello "),
            SimpleNamespace(start=1.25, end=2.5, text="world"),
        ]
        info = SimpleNamespace(language="en", language_probability=0.98, duration=2.5)
        return segments, info


class TranscriptionTests(unittest.TestCase):
    def test_plain_transcript_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            media = Path(temp_dir) / "voice.ogg"
            media.write_bytes(b"fake")
            with mock.patch.object(transcribe_media, "load_whisper_model", return_value=FakeModel()):
                result = transcribe_media.transcribe(media)
        self.assertEqual("Hello world", result["text"])
        self.assertEqual("en", result["language"])
        self.assertEqual(2, len(result["segments"]))

    def test_missing_file_returns_cli_error(self) -> None:
        self.assertEqual(2, transcribe_media.main(["missing.ogg"]))

    def test_runtime_defaults_to_cached_models_only(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            media = Path(temp_dir) / "voice.ogg"
            media.write_bytes(b"fake")
            with mock.patch.object(transcribe_media, "load_whisper_model", return_value=FakeModel()) as load:
                code = transcribe_media.main([str(media)])
        self.assertEqual(0, code)
        self.assertTrue(load.call_args.kwargs["local_files_only"])


if __name__ == "__main__":
    unittest.main()
