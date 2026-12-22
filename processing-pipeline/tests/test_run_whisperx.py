"""Tests for run_whisperx() failure detection.

Run from processing-pipeline/:  python -m unittest discover tests
"""
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import whisperx_recorder  # noqa: E402


def fake_whisperx(dirpath: str, body: str) -> str:
    """Write an executable shell script that stands in for the whisperx CLI."""
    path = os.path.join(dirpath, 'whisperx')
    with open(path, 'w') as f:
        f.write('#!/bin/sh\n' + body + '\n')
    os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
    return path


class RunWhisperxTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = os.path.join(self.tmp.name, 'transcript')
        os.makedirs(self.out)
        self.audio = os.path.join(self.tmp.name, 'a.wav')
        Path(self.audio).touch()

    def tearDown(self):
        self.tmp.cleanup()

    def run_with(self, body: str):
        exe = fake_whisperx(self.tmp.name, body)
        with mock.patch.object(whisperx_recorder, 'WHISPERX_PATH', exe):
            return whisperx_recorder.run_whisperx(self.audio, self.out, diarize=False)

    def test_crash_reports_failure(self):
        self.assertIs(self.run_with('echo "ImportError: boom" >&2; exit 1'), False)

    def test_exit_zero_without_transcript_reports_failure(self):
        self.assertIs(self.run_with('exit 0'), False)

    def test_success_with_transcript(self):
        self.assertIs(self.run_with(f'touch "{self.out}/a.txt"; exit 0'), True)


if __name__ == '__main__':
    unittest.main()
