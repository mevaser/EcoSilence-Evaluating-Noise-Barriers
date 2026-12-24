import sys
from unittest import TestCase
from unittest.mock import MagicMock, patch
from ecosilence.sources import hardware, serial_lines
from ecosilence.capture import collect


class TransportTests(TestCase):
    def test_incomplete_packet_is_not_two_frames(self):
        port = MagicMock()
        port.read_until.side_effect = [b"999,", b"1,100,2,3,4,5\n", b"2,200,3,4,5,6\n"]
        frames, quality = collect(serial_lines(port), 1)
        self.assertEqual(frames[0].seq, 2)
        self.assertEqual(quality["invalid"], 1)

    def test_close_even_on_disconnect(self):
        serial = MagicMock()
        connection = serial.Serial.return_value
        device = connection.__enter__.return_value
        device.read_until.side_effect = OSError("disconnected")
        with patch.dict(sys.modules, serial=serial), patch("time.sleep"):
            with self.assertRaises(OSError), hardware("mock") as source:
                collect(source, 2)
        connection.__exit__.assert_called_once()
        device.reset_input_buffer.assert_called_once()

    def test_no_pairs_without_global_difference(self):
        from ecosilence.analysis import analyze

        result = analyze([[(i + j) % 4 for j in range(4)] for i in range(8)])
        self.assertEqual(result["pairs"], [])
