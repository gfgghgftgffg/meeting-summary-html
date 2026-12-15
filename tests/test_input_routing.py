import io
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts import prepare_meeting_input as preparation


class InputRoutingTests(unittest.TestCase):
    def test_text_input_does_not_use_bailian(self):
        with tempfile.TemporaryDirectory() as temp:
            root_path = Path(temp)
            source = root_path / "meeting.md"
            source.write_text("# Notes\n\nA confirmed decision.", encoding="utf-8")
            output = root_path / "out"
            manifest = preparation.prepare([source], output, "auto", "MISSING_KEY")
            self.assertFalse(manifest["used_bailian"])
            self.assertEqual(manifest["input_kinds"], ["text"])
            self.assertIn("A confirmed decision.", Path(manifest["transcript_path"]).read_text(encoding="utf-8"))

    @patch.object(preparation, "transcribe")
    def test_native_media_and_mixed_inputs(self, transcribe):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "meeting.wav"
            source.write_bytes(b"not-a-real-audio-file")
            notes = Path(temp) / "notes.txt"
            notes.write_text("notes", encoding="utf-8")
            output = Path(temp) / "out"
            for inputs in ([source], [notes, source], [source, notes]):
                manifest = preparation.prepare(inputs, output, "auto", "MISSING_KEY")
                self.assertEqual(manifest["source_files"], list(map(str, inputs)))
                self.assertIsNone(manifest["transcript_path"])
                self.assertFalse(manifest["used_bailian"])
                self.assertFalse(output.exists())
            transcribe.assert_not_called()

    @patch.object(preparation, "transcribe", return_value="spoken words")
    def test_explicit_bailian_only_transcribes_media(self, transcribe):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            notes, audio = root / "notes.md", root / "meeting.M4A"
            notes.write_text("written notes", encoding="utf-8")
            audio.write_bytes(b"sample")
            manifest = preparation.prepare([notes, audio], root, "auto", "KEY", use_bailian=True)
            transcribe.assert_called_once_with(audio, root, 2, "auto", "KEY")
            self.assertTrue(manifest["used_bailian"])
            content = Path(manifest["transcript_path"]).read_text(encoding="utf-8")
            self.assertLess(content.index("written notes"), content.index("spoken words"))

    @patch.object(preparation, "transcribe")
    @patch("sys.stdout", new_callable=io.StringIO)
    def test_cli_defaults_to_original_media(self, stdout, transcribe):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "meeting.mp3"
            source.write_bytes(b"sample")
            result = preparation.main(["--input", str(source), "--output-dir", temp])
            self.assertEqual(result, 0)
            manifest = json.loads(stdout.getvalue())
            self.assertEqual(manifest["source_files"], [str(source.resolve())])
            self.assertIsNone(manifest["transcript_path"])
            transcribe.assert_not_called()

    def test_unknown_utf8_file_is_text(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "meeting.custom"
            source.write_text("timestamped transcript", encoding="utf-8")
            self.assertEqual(preparation.detect_kind(source), "text")


if __name__ == "__main__":
    unittest.main()
