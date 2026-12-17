import tempfile
import unittest
from pathlib import Path

from eml_to_mbox import convert_eml_to_mbox


class DeduplicationTests(unittest.TestCase):
    def test_forwarded_message_id_does_not_deduplicate_outer_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            forwarded = b'Message-ID: <shared@example.org>\r\n\r\nOriginal text'
            for subject in (b'First', b'Second'):
                (root / (subject.decode() + '.eml')).write_bytes(
                    b'Subject: ' + subject + b'\n\nForwarded message:\r\n' + forwarded
                )
            output = root / 'out.mbox'
            convert_eml_to_mbox(folder, output, dedupe=True)
            result = output.read_bytes()
            self.assertIn(b'Subject: First', result)
            self.assertIn(b'Subject: Second', result)

    def test_matching_header_ids_are_still_deduplicated(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, newline in [('a.eml', b'\r\n'), ('b.eml', b'\n')]:
                (root / name).write_bytes(
                    b'Message-ID: <same@example.org>' + newline * 2 + b'Body'
                )
            output = root / 'out.mbox'
            convert_eml_to_mbox(folder, output, dedupe=True)
            self.assertEqual(output.read_bytes().count(b'Message-ID:'), 1)
