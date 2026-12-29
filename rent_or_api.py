"""Price a single vLLM endpoint from its measured throughput. Standard library only.

Run python3 rent_or_api.py --help. A saved result is read locally. The only
network request fetches FastGPU's public, unfiltered table of serving runs.
"""
import argparse
import datetime as dt
import json
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

SITE = 'https://fastgpu.co'
SOURCE = SITE + '/api/v1/serving-speeds'
START, STOP = dt.date(2027, 1, 1), dt.date(2027, 4, 1)
DAYS = (STOP - START).days
MILLION = D(1000000)


def number(value, name, minimum=0, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float, D)):
        raise ValueError(f'Check {name}.')
    n = D(str(value))
    if not n.is_finite() or n < minimum or (maximum is not None and n > maximum):
        raise ValueError(f'Check {name}.')
    return n


def money(n):
    return '$' + format(n.quantize(D('0.01'), rounding=ROUND_HALF_UP), ',.2f')


def page(path, source, tag):
    return SITE + path + '?' + urlencode(dict(utm_source=source, utm_medium='benchmark',
        utm_campaign='vllm-rent-or-api', utm_content=tag))


def read_prices():
    req = Request(SOURCE, headers={'User-Agent': 'FastGPU-Serving-Budget', 'Accept': 'application/json'})
    with urlopen(req, timeout=30) as reply:
        return json.load(reply, parse_float=D)


def observation(result):
    # vllm bench serve --save-result. Count generated tokens only for capacity.
    completed = number(result.get('completed'), 'completed requests', 1)
    if completed % 1 or number(result.get('failed'), 'failed requests') != 0:
        raise ValueError('Use a run with completed requests and no failures.')
    tokens_in = number(result.get('total_input_tokens'), 'input tokens')
    tokens_out = number(result.get('total_output_tokens'), 'output tokens', 1)
    seconds = number(result.get('duration'), 'duration', D('0.000001'))
    speed = number(result.get('output_throughput'), 'output throughput', D('0.000001'))
    if abs(speed * seconds / tokens_out - 1) > D('0.01'):
        raise ValueError('Check output_throughput against total_output_tokens and duration.')
    return tokens_in / completed, tokens_out / completed, speed


def compare(feed, *, model='openai/gpt-oss-20b', users=16, requests=10000, hours=24,
            input_rate=0.15, output_rate=0.60, headroom=30, overhead=0,
            gpu=None, result=None, source='github'):
    stamp = dt.datetime.fromisoformat(feed['prices_as_of'].replace('Z', '+00:00'))
    age = (dt.datetime.now(dt.timezone.utc) - stamp).total_seconds()
    if feed.get('stale') is not False or not -60 <= age <= 2400:
        raise ValueError('Prices need a refresh. Try again after the next market update.')
    hours = number(hours, 'hours per day', D('0.01'), 24)
    requests = number(requests, 'requests per day', 1, 10**12)
    if requests % 1:
        raise ValueError('Use a whole number of requests per day.')
    headroom = number(headroom, 'percent held back', 0, 99)
    overhead = number(overhead, 'quarterly extras', 0, 10**9)
    in_rate = number(input_rate, 'API input price', 0, 10**6)
    out_rate = number(output_rate, 'API output price', 0, 10**6)
    if result is None:
        tin = number(feed['prompt_tokens'], 'measured prompt length', 1)
        tout = number(feed['answer_tokens'], 'measured output length', 1)
        rows = [r for r in feed['rows'] if r['model_repo'] == model and r['users_at_once'] == users]
        if not rows:
            raise ValueError('No matching measurement. Check the exact model and concurrency in ' + SOURCE)
        name = f"{model}, {users} concurrent, timed {feed['measured_on']}"
    else:
        if not gpu:
            raise ValueError('Specify the GPU slug from your own one-card run.')
        tin, tout, speed = observation(result)
        rows = [r for r in feed['rows'] if urlsplit(r['prices_url']).path == '/gpus/' + gpu][:1]
        if not rows:
            raise ValueError('That GPU has no serving price in this table. See ' + SOURCE)
        name = 'Your local vLLM run on ' + gpu
    per_request = (tin * in_rate + tout * out_rate) / MILLION
    api = per_request * requests * DAYS
    cards = []
    for row in rows:
        path = urlsplit(row['prices_url']).path
        if not path.startswith('/gpus/') or '/' in path[6:] or (gpu and path != '/gpus/' + gpu):
            continue
        if row.get('price_usd_hr') is None or not row.get('price_cloud'):
            continue
        rate = number(row['price_usd_hr'], 'GPU price', D('0.01'))
        if result is None:
            speed = number(row['output_tokens_per_second'], 'output throughput', D('0.000001'))
        capacity = int((speed * 3600 * hours * (1 - headroom / 100) / tout).to_integral_value(rounding=ROUND_FLOOR))
        rent = rate * hours * DAYS + overhead
        threshold = int((rent / (per_request * DAYS)).to_integral_value(rounding=ROUND_CEILING)) if per_request else None
        status = ('Over capacity' if requests > capacity else
                  'Same cost' if rent == api else 'Rent costs less' if rent < api else 'API costs less')
        cards.append(dict(gpu=row['gpu'], cloud=row['price_cloud'], hourly=rate, rent=rent, speed=speed,
            capacity=capacity, break_even=threshold if threshold is not None and threshold <= capacity else None,
            status=status, page=page(path, source, 'rates') + '#offers',
            first_ms=row.get('first_token_ms') if result is None else result.get('median_ttft_ms')))
    if not cards:
        raise ValueError('No current rates for this choice. See ' + SOURCE)
    return dict(name=name, prices=feed['prices_as_of'], tin=tin, tout=tout, requests=requests,
        hours=hours, in_rate=in_rate, out_rate=out_rate, overhead=overhead, headroom=headroom, api=api,
        cards=sorted(cards, key=lambda x: (x['capacity'] < requests, x['rent'])), source=source)


def report(plan):
    p = plan
    print('Q1 2027 |', p['name'])
    print('Rates as of', p['prices'], SOURCE)
    print(f"{p['requests']:,} requests/day, {p['tin']:,.2f} input and {p['tout']:,.2f} output tokens per request")
    print(f"API estimate {money(p['api'])} = {DAYS} days x requests/day x "
          f"(input tokens x ${p['in_rate']} + output tokens x ${p['out_rate']}) / 1,000,000")
    print(f"GPU estimate = {DAYS} days x {p['hours']} billed hours/day x hourly price + {money(p['overhead'])} extras")
    print(f"Capacity/day = generated tokens/s x 3,600 x hours/day x {100-p['headroom']}% / output tokens per request")
    print("Break-even is the first whole daily volume where API cost covers the rental, within that capacity.")
    for r in p['cards']:
        crossing = f"{r['break_even']:,}/day" if r['break_even'] is not None else 'unreachable on one card'
        print(f"\n{r['gpu']} on {r['cloud']} at {money(r['hourly'])}/h | {money(r['rent'])} | {r['status']}")
        print(f"{r['speed']:,} output tokens/s | capacity {r['capacity']:,}/day | break-even {crossing}")
        if r['first_ms'] is not None:
            print(f"Median wait for the first token in this test: {number(r['first_ms'], 'first token wait'):,.0f} ms")
        print(r['page'])
    print('\nCheck peak load, response quality and latency separately. Capacity assumes steady traffic during billed hours.')
    print('Current rates held constant. Include disk, transfer and operations in extras. No taxes, discounts or free credit included.')
    for label, path, tag in [('Size an endpoint', '/gpu-inference-cost-calculator', 'serve'),
                              ('Price fine-tuning or batch jobs', '/gpu-job-cost-calculator', 'train'),
                              ('Compare current rentals', '/gpu-pricing', 'prices')]:
        print(label, page(path, p['source'], tag))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='openai/gpt-oss-20b', help='Exact model_repo from the serving table')
    parser.add_argument('--users', type=int, default=16, help='Measured concurrency')
    parser.add_argument('--requests', type=int, default=10000, help='Requests per day')
    parser.add_argument('--hours', type=float, default=24, help='Billed GPU hours per day')
    parser.add_argument('--input-rate', type=float, default=0.15, help='Example USD per million prompt tokens')
    parser.add_argument('--output-rate', type=float, default=0.60, help='Example USD per million generated tokens')
    parser.add_argument('--overhead', type=float, default=0, help='USD for the entire quarter, per GPU alternative')
    parser.add_argument('--headroom', type=float, default=30, help='Percentage of throughput set aside for peaks')
    parser.add_argument('--gpu', help='One GPU slug, e.g. h100-sxm. Required with --result')
    parser.add_argument('--result', type=Path, help='Local JSON from a single GPU vllm bench serve --save-result')
    args = vars(parser.parse_args())
    try:
        if args['result'] is not None:
            args['result'] = json.loads(args['result'].read_text(), parse_float=D)
            if not isinstance(args['result'], dict):
                raise ValueError('Expected one benchmark result object.')
        report(compare(read_prices(), **args))
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError) as exc:
        parser.exit(1, f"Could not price this run. {exc}\n")


if __name__ == '__main__':
    main()
