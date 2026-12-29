"""Contract tests for ShotTour.cs and Gfx15Bench.cs timing lines."""
import unittest

import world_perf as perf


def tour_log(rows):
    lines = [f"AMHERST shot tour {len(rows)} shots 1920x1080 quality=1.00 offscreen=True"]
    for r in rows:
        lines.append(
            f"AMHERST shot {r['name']} timing frames 400 mean 10.00 ms p95 12.00 ms "
            "cpu mean 6.00 p95 6.60 gpu mean 0.00 p95 0.00 mode free "
            f"hour {int(r['hour'])}.00 night 0.00 weather {r['weather']} cars 20 walkers 9 quality 1.00"
        )
    return '\n'.join(lines + ["AMHERST shot tour passed"])


class WorldPerf(unittest.TestCase):
    def test_all_views(self):
        views = perf.views()
        quality, samples = perf.tour(tour_log(views), views)
        self.assertEqual(quality, '1.00')
        self.assertEqual(len(samples), 100)
        self.assertEqual(list(perf.issues(samples)), [])
        for area in ('town', 'road', 'farm', 'woods'):
            self.assertEqual(sum(name.startswith(area+'-') for name in samples), 25)

    def test_invalid_run(self):
        views = perf.views()[:2]
        source = tour_log(views)
        for old, new in [
            ('tour passed', 'tour aborted'), ('1920x1080', '960x540'),
            ('offscreen=True', 'offscreen=False'), ('frames 400', 'frames 0'),
            ('frames 400', 'frames 7200'), ('mean 10.00', 'mean NaN'),
            ('weather 0', 'weather 2'), ('hour 12.00', 'hour 9.00'),
            ('quality 1.00', 'quality 0.50'), ('mode free', 'mode walk'),
            (views[0]['name'], views[1]['name']), ('timing frames', 'missing')
        ]:
            with self.subTest(change=old), self.assertRaises(ValueError):
                perf.tour(source.replace(old, new, 1), views)

    def test_completion_marker_inside_diagnostic(self):
        views = perf.views()
        log = tour_log(views).replace('AMHERST shot tour passed',
                                     'Expected "AMHERST shot tour passed" before shutdown')
        with self.assertRaisesRegex(ValueError, 'Expected one completed shot tour'):
            perf.tour(log, views)

    def test_relative_and_absolute_limits(self):
        def check(mean, p95):
            return list(perf.issues({'a': perf.timing(250, mean, p95)},
                                    {'a': perf.timing(300, '10.00', '15.00')}))
        self.assertEqual(check('11.00', '16.50'), [])
        self.assertEqual(len(check('11.01', '16.50')), 1)
        self.assertEqual(len(check('10.00', '16.51')), 1)
        self.assertEqual(len(check('10.00', '16.67')), 1)
        self.assertEqual(len(check('10.00', '16.68')), 2)

    def test_guided_drive(self):
        source = ('AMHERST gfx drive 60 s, 1920x1080, riding True\n'
                  'AMHERST gfx drive result: 3600 frames, 784 m, 60.0 fps, frame 15.00 '
                  'p95 16.67 p99 21.00 worst 32.6 | gpu 6.55 p95 8.77')
        settings, sample = perf.ride(source)
        self.assertEqual(settings, ('60', '1920x1080'))
        self.assertEqual(list(perf.issues({'drive': sample})), [])
        for bad in [source.replace("784 m", "0 m"), source * 2, source.replace("True", "False")]:
            with self.assertRaises(ValueError):
                perf.ride(bad)


if __name__ == '__main__':
    unittest.main()
