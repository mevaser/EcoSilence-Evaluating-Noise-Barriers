import unittest
from ecosilence.capture import collect, parse, summarize
from ecosilence.sources import simulate


class StreamTests(unittest.TestCase):
    def test_sparse_reads(self):
        def sparse():
            for line in simulate(80):
                yield from [b""] * 9
                yield line

        frames, log = collect(sparse(), 80)
        self.assertEqual(len(summarize(frames, 10)), 8)
        self.assertEqual(log["empty"], 720)
        with self.assertRaises(EOFError):
            collect(simulate(8), 80)

    def test_atomic(self):
        rows = [b"910,20,bad,40\n"] + [b"10,20,30,40\r\n"] * 10
        frames, log = collect(rows, 10, legacy=True)
        self.assertEqual(summarize(frames, 10), [(10.0, 20.0, 30.0, 40.0)])
        self.assertEqual(log["invalid"], 1)

    def test_limits(self):
        for bad in [
            b"0,0,1,2,3,4",
            b"0,0,1,2,-1,4\n",
            b"0,0,1,2,3,1024\n",
            b"0,0,1,2,3,4,5\n",
            b"\xff\n",
            b"1" * 200 + b"\n",
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse(bad)

    def test_order_and_loss(self):
        data = list(simulate(5))
        frames, log = collect([data[i] for i in (0, 1, 1, 0, 4)], 3)
        self.assertEqual([f.seq for f in frames], [0, 1, 4])
        self.assertEqual((log["missing"], log["out_of_order"]), (2, 2))

    def test_timeout(self):
        ticks = iter([0, 0, 2])
        with self.assertRaises(TimeoutError):
            collect([b"", b""], 1, timeout=1, clock=lambda: next(ticks))

    def test_disconnect(self):
        def source():
            yield next(simulate(1))
            raise OSError("unplugged")

        with self.assertRaises(OSError):
            collect(source(), 10)

    def test_precision(self):
        frames, _ = collect([b"0,0,1,2,3,4\n", b"1,100,2,3,4,5\n"], 2)
        self.assertEqual(summarize(frames, 2)[0][0], 1.5)
        with self.assertRaises(ValueError):
            summarize(frames, 3)

    def test_seeded(self):
        self.assertEqual(list(simulate(100, seed=42)), list(simulate(100, seed=42)))
        frames, _ = collect(simulate(50, drift=500), 50)
        self.assertEqual(frames[-1].ms, 4900)
