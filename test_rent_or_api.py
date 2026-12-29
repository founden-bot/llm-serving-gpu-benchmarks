"""Offline checks for rent_or_api. Prices below are test inputs, never public quotes."""
import datetime as dt
import unittest
from decimal import Decimal
from rent_or_api import compare, observation


class Tests(unittest.TestCase):
    def setUp(self):
        self.feed = dict(stale=False, prices_as_of=dt.datetime.now(dt.timezone.utc).isoformat(),
                         measured_on='test', prompt_tokens=1000, answer_tokens=500,
                         rows=[dict(model_repo='test', users_at_once=1, gpu='A', price_cloud='test',
                                    output_tokens_per_second=100, price_usd_hr=1, first_token_ms=80,
                                    prices_url='https://fastgpu.co/gpus/a')])
        self.measurement = dict(completed=2, failed=0, total_input_tokens=2000,
            total_output_tokens=1000, duration=10, output_throughput=100)

    def plan(self, **args):
        return compare(self.feed, **dict(dict(model='test', users=1, requests=1000,
            input_rate=1, output_rate=2, hours=2, headroom=25), **args))

    def test_equal(self):
        p = self.plan()
        self.assertEqual(p['api'], 180)
        c = p['cards'][0]
        self.assertEqual((c['break_even'], c['capacity'], c['status']), (1000, 1080, 'Same cost'))
        self.assertEqual(self.plan(requests=1081)['cards'][0]['status'], 'Over capacity')
        self.assertEqual(self.plan(requests=1079)['cards'][0]['status'], 'Rent costs less')
        self.assertEqual(self.plan(overhead=0.1)['cards'][0]['break_even'], 1001)
        self.assertIsNone(self.plan(overhead=200)['cards'][0]['break_even'])
        self.assertIsNone(self.plan(input_rate=0, output_rate=0)['cards'][0]['break_even'])

    def test_user_result(self):
        self.assertEqual(observation(self.measurement), (1000, 500, 100))
        self.assertEqual(self.plan(result=self.measurement, gpu='a')['cards'][0]['capacity'], 1080)
        for changes in (dict(failed=1), dict(duration=0), dict(total_output_tokens=0),
                        dict(output_throughput=200), dict(completed=0)):
            with self.assertRaises(ValueError):
                observation(dict(self.measurement, **changes))

    def test_invalid(self):
        for changes in (dict(hours=0), dict(hours=25), dict(headroom=100), dict(model='unknown'),
                        dict(requests=0), dict(requests=1.5), dict(output_rate=Decimal('NaN')),
                        dict(result=self.measurement), dict(gpu='unknown')):
            with self.assertRaises(ValueError):
                self.plan(**changes)
        self.feed['stale'] = True
        with self.assertRaises(ValueError):
            self.plan()


if __name__ == '__main__':
    unittest.main()
