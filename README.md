# LLM serving speed per GPU, measured with vLLM

How many tokens per second one rented GPU serves with vLLM, for 1, 16, 64 and 256 people asking at once, on open models from 8B to 120B parameters. Every speed was timed on a real machine, and the rental price and cost per million tokens beside it refresh every day. Open data by [FastGPU](https://fastgpu.co/llm-tokens-per-second?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks).

<!-- live -->
Tokens per second with 64 people asking at once, then dollars per million answer tokens at the card's price of Dec 26, 04:01 UTC. An empty cell was not timed: the model does not fit that card, or we did not run it there.

| GPU | Rent now | gpt-oss-20b (MXFP4) | Qwen3 8B (FP8) | Qwen4-35B-A3B (FP8) | Muse Glimmer 1.5 30B (NVFP4) |
|---|---:|---:|---:|---:|---:|
| **H100 SXM** | [$1.79/hr](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [5,027](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.099](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [5,699](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.087](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,472](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.143](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  |
| **RTX PRO 6000** | [$0.76/hr](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [4,821](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.044](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,338](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.063](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,808](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.117](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,883](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.112](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |
| **RTX 5090** | [$0.27/hr](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [4,430](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.017](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,283](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.023](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  |  |

### Cheapest card for each model

Of the cards that write the first word within 5 seconds.

- **gpt-oss-20b** (MXFP4): RTX 5090 makes 4,430 tokens per second for 64 people at once, $0.017 per million answer tokens at $0.27/hr from Packet.ai. The quickest was H100 SXM, 5,027 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Qwen3 8B** (FP8): RTX 5090 makes 3,283 tokens per second for 64 people at once, $0.023 per million answer tokens at $0.27/hr from Packet.ai. The quickest was H100 SXM, 5,699 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Qwen4-35B-A3B** (FP8): RTX PRO 6000 makes 1,808 tokens per second for 64 people at once, $0.117 per million answer tokens at $0.76/hr from Packet.ai. The quickest was H100 SXM, 3,472 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Muse Glimmer 1.5 30B** (NVFP4): RTX PRO 6000 makes 1,883 tokens per second for 64 people at once, $0.112 per million answer tokens at $0.76/hr from Packet.ai. [Every card](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
<!-- /live -->

**[Pick your model and load, and rent a card](https://fastgpu.co/llm-tokens-per-second?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)** · [Hugging Face dataset](https://huggingface.co/datasets/fastgpu/llm-serving-gpu-benchmarks) · [Hugging Face Space](https://huggingface.co/spaces/fastgpu/llm-tokens-per-second-by-gpu) · [Zenodo DOI 10.5281/zenodo.25646179](https://doi.org/10.5281/zenodo.25646179)

Some of the links are from our partners. We might earn a commission if you click one.

## Use the data

[`llm-serving-gpu-benchmarks.csv`](llm-serving-gpu-benchmarks.csv) has one row per card, model and number of people. Or explore the live table and KV-cache cliff in Google Colab (no GPU required): [Open `q1_2027_llm_serving_speeds_benchmark.ipynb` in Colab](https://colab.research.google.com/github/founden-bot/llm-serving-gpu-benchmarks/blob/main/notebooks/q1_2027_llm_serving_speeds_benchmark.ipynb). The same rows with the price of this moment, no key needed:

```bash
curl "https://fastgpu.co/api/v1/serving-speeds?model=gpt-oss-20b&users=64"
curl "https://fastgpu.co/api/v1/serving-speeds?format=csv"
```

## Time your own card

On a machine with an NVIDIA GPU and vLLM (the `vllm/vllm-openai` image has everything):

```bash
python3 time_serving.py '[["openai/gpt-oss-20b", [], [1, 16, 64, 256]]]'
```

Each entry is a Hugging Face model, extra `vllm serve` options, and how many people ask at once. It downloads the model, serves it, loads it with `vllm bench serve` and writes one line of JSON per load to `/root/out/results.jsonl`. Did you time a card that is missing here? Open an issue with that file and we add it, with your name if you like.

## How it was timed

- One card per machine, rented for this and running nothing else.
- Questions of 1,024 random tokens, answers of exactly 512. As soon as an answer is done, that person's next question goes in.
- Prefix caching and speculative decoding are off, so nothing is answered from memory or guessed ahead.
- The same vLLM build on every card. Its version, the driver, the processor and the power draw are in [`raw/`](raw), with every line the timer wrote.
- A combination that is missing was not timed: the model does not fit the card, or we did not run it there. Nothing is estimated.

Your own service will differ. Longer questions slow a card down, and people who pause between questions leave it partly idle, so each token costs more than here.

## Licence

Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with a link to https://fastgpu.co/llm-tokens-per-second. Code: MIT.
