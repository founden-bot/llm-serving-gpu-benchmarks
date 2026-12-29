"""Generate a standalone Colab workbook from the tested Python calculator."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
cells = []


def add(key, body, code=False):
    cell = dict(id=key, cell_type='code' if code else 'markdown',
                metadata={'id': key}, source=body.strip().splitlines(keepends=True))
    if code:
        cell.update(outputs=[], execution_count=None)
    cells.append(cell)


add('intro', """
# When does a rented GPU beat a per-token API?

Use a CPU notebook and run all cells. Compare one self-hosted vLLM endpoint with the same request volume on an API for January through March 2027. Then price repeated training runs separately. No API key, GPU allocation or package installation.

**Replace the example inputs** with your actual API bill rates and request volume. Pick the number of people generating answers at once during the benchmark. One quiet user and a queue of simultaneous users can get very different results on the same GPU. The rates below are assumptions, not vendor quotes.

[See the measurements](https://fastgpu.co/llm-tokens-per-second?utm_source=colab&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=method) · [Check rental prices](https://fastgpu.co/gpu-pricing?utm_source=colab&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=prices) · [Size a different model](https://fastgpu.co/gpu-inference-cost-calculator?utm_source=colab&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=serve)
""")
add('inputs', '''
# @title Your endpoint
MODEL = "openai/gpt-oss-20b" # @param ["openai/gpt-oss-20b","openai/gpt-oss-120b","Qwen/Qwen3-8B-FP8","Qwen/Qwen3-32B-AWQ","Qwen/Qwen4-35B-A3B-FP8","meta-models/Muse-Glimmer-1.5-30B-NVFP4"]
CONCURRENT_USERS = 16 # @param [1,16,64,256] {type:"raw"}
REQUESTS_PER_DAY = 10000 # @param {type:"integer"}
BILLED_HOURS_PER_DAY = 24 # @param {type:"number"}
API_USD_PER_MILLION_INPUT = 0.15 # @param {type:"number"}
API_USD_PER_MILLION_OUTPUT = 0.60 # @param {type:"number"}
RESERVED_CAPACITY_PERCENT = 30 # @param {type:"number"}
QUARTERLY_GPU_EXTRAS_USD = 0 # @param {type:"number"}
''', True)
add('math', """
The test measures **aggregate generated tokens per second**, including time spent processing prompts. Dividing by the generated tokens in each answer gives the number of requests served per second. The API charge counts both prompts and answers. The GPU bill includes every hour the endpoint stays online, even if requests stop.

Set aside capacity for peaks and include the cost of disk, network and operations in extras. Set billed hours to the full day for a service that stays up. The time to the first token is the median in that test. A daily average cannot tell you if bursts will meet a response deadline.
""")
core = (root / 'rent_or_api.py').read_text().split('def main():')[0]
add('functions', '# @title Calculation and live data reader\n' + core, True)
add('compare', """
# @title Compare one GPU with your API
plan = compare(read_prices(), model=MODEL, users=CONCURRENT_USERS, requests=REQUESTS_PER_DAY,
    hours=BILLED_HOURS_PER_DAY, input_rate=API_USD_PER_MILLION_INPUT,
    output_rate=API_USD_PER_MILLION_OUTPUT, headroom=RESERVED_CAPACITY_PERCENT,
    overhead=QUARTERLY_GPU_EXTRAS_USD, source='colab')
report(plan)
""", True)
add('trainintro', """
## What if you also fine-tune?

Price a separate Qwen3 8B adapter training schedule. Enter tokens **per run**, counting all epochs. Each choice uses measured throughput on a single card, the planned billable time, and an on-demand quote with reported stock. The estimate excludes preparation, storage, interruptions and idle time. These runs are independent of the endpoint above. Reusing the same machine would require scheduling around the live service.

[Adjust the training workload](https://fastgpu.co/gpu-job-cost-calculator?workload=qlora&model=Qwen3+8B&utm_source=colab&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=train) · [Inspect the original training tests](https://huggingface.co/datasets/fastgpu/llm-finetune-gpu-benchmarks)
""")
add('training', '''
# @title Cost of a quarter of separate fine-tunes
METHOD = "qlora" # @param ["lora","qlora"]
TRAINING_TOKENS = 50000000 # @param {type:"integer"}
RUNS_THIS_QUARTER = 13 # @param {type:"integer"}
if METHOD not in ('lora','qlora') or not isinstance(TRAINING_TOKENS,int) or not 1 <= TRAINING_TOKENS <= 10**10:
    raise ValueError("Check the method and token count.")
if not isinstance(RUNS_THIS_QUARTER,int) or RUNS_THIS_QUARTER < 1:
    raise ValueError("Use a positive number of runs.")
args = dict(workload=METHOD, model='Qwen3 8B', tokens=TRAINING_TOKENS, seq=2048, batch=4, mfu='timed')
url = SITE + '/api/v1/job-cost?' + urlencode(dict(args, limit=100))
with urlopen(Request(url, headers={'User-Agent':'FastGPU-Serving-Budget'}),timeout=30) as reply:
    job = json.load(reply,parse_float=D)
timestamp = dt.datetime.fromisoformat(job['updated_at'].replace('Z','+00:00'))
if job.get('stale') is not False or not -60 <= (dt.datetime.now(dt.timezone.utc)-timestamp).total_seconds() <= 2400:
    raise ValueError('Prices need a refresh. Try again after the next market update.')
if job['workload']['kind'] != METHOD or job['workload']['model'] != args['model']:
    raise ValueError('Check the model and method in the planner.')
offers = []
for conf in job['configurations']:
    price = conf.get('on_demand')
    if not price or not conf.get('measured_timing') or conf['gpu_count'] != 1:
        continue
    if price.get('offer_type') != 'on-demand' or price.get('availability') not in ('in-stock', 'low'):
        continue
    offers.append((price['total_usd'], price['billed_hours'], conf['gpu'], price['provider_label']))
print(job['workload']['summary'], '|', job['updated_at'], url)
for cost, billed, gpu, cloud in sorted(offers):
    print(f"{gpu} on {cloud}: {billed} billed hours per run, {money(cost)} x {RUNS_THIS_QUARTER} runs = {money(cost*RUNS_THIS_QUARTER)}")
if not offers:
    print('No measured single-card rentals with reported stock for this job.')
print('Review your exact job and compare spot prices:')
print(page('/gpu-job-cost-calculator','colab','train') + '&' + urlencode(args))
''', True)
add('close', """
## Recheck before renting

The live prices can change before your training or inference run. Test your own requests and model quality before committing. A single-card result does not predict a shared slice or multiple GPUs.

For a private workload, [run the Python version locally](https://github.com/founden-bot/llm-serving-gpu-benchmarks/blob/main/rent_or_api.py) with your own single-GPU `vllm bench serve --save-result` JSON. It fetches the same public table for everyone and keeps the file on your machine. [Compare a mixed training and inference schedule](https://huggingface.co/spaces/fastgpu/gpu-workload-budget).

Measurements and prices from [FastGPU](https://fastgpu.co/llm-tokens-per-second?utm_source=colab&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=measurements) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The projections and usage assumptions in this notebook are separate from the measured data.
""")
book = dict(nbformat=4, nbformat_minor=5, cells=cells, metadata=dict(
    kernelspec=dict(name='python3', display_name='Python 3', language='python'),
    colab={'name': 'Rent a GPU or pay per token?'}))
(root / 'notebooks/vllm_rent_or_api.ipynb').write_text(json.dumps(book, indent=1, ensure_ascii=False)+'\n')
