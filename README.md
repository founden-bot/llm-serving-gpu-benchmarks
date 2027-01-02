# LLM serving speed per GPU, measured with vLLM

> **Q1 2027 Live Calculator & Spot vs On-Demand:** Size any model or VRAM target for live `$/hr`, `$/1M output tokens`, `$0` egress, and Spot vs Flat Monthly clouds at [fastgpu.co/calculator](https://fastgpu.co/calculator?utm_source=github&utm_medium=readme&utm_campaign=vllm-benchmarks) and [fastgpu.co/spot-vs-on-demand](https://fastgpu.co/spot-vs-on-demand?utm_source=github&utm_medium=readme&utm_campaign=vllm-benchmarks).

How many tokens per second one rented GPU serves with vLLM, for 1, 16, 64 and 256 people asking at once, on open models from 8B to 120B parameters. Every speed was timed on a real machine, and the rental price and cost per million tokens beside it refresh every day. Open data by [FastGPU](https://fastgpu.co/llm-tokens-per-second?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks).

**[Rent a GPU or keep paying per token?](https://colab.research.google.com/github/founden-bot/llm-serving-gpu-benchmarks/blob/main/notebooks/vllm_rent_or_api.ipynb)** Run the CPU notebook with your daily traffic and API prices. It calculates the break-even request volume on each measured GPU, flags when a single card cannot keep up, and prices a separate quarter of QLoRA or LoRA training.

### Price your own vLLM benchmark

With Python 3 and the standard library, run the following from the repository. The API prices below are examples in dollars per million input and output tokens. Replace them with your own rates.

```sh
python3 rent_or_api.py --model openai/gpt-oss-20b --users 16 --requests 10000 --input-rate 0.15 --output-rate 0.60
```

If you saved one successful single-GPU [vLLM serving benchmark](https://docs.vllm.ai/en/latest/benchmarking/cli/) with `--save-result`, use the JSON on your own machine. Set the GPU slug to the exact card tested. No prompts, file contents or request volumes leave your machine. The tool fetches the same [public pricing and timing table](https://fastgpu.co/api/v1/serving-speeds) for every calculation.

```sh
python3 rent_or_api.py --gpu h100-sxm --result result.json --requests 20000 --hours 24 --headroom 30
```

The cost comparison counts **all billed hours**, including idle time. Daily capacity uses total generated tokens per second, the measured answer length and the fraction of capacity you keep free for bursts. Check tail latency on your traffic before committing. Use `--overhead` for quarterly disk, transfer and operating costs. [Compare rentals](https://fastgpu.co/gpu-pricing?utm_source=github&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=prices) or [size your own endpoint](https://fastgpu.co/gpu-inference-cost-calculator?utm_source=github&utm_medium=benchmark&utm_campaign=vllm-rent-or-api&utm_content=serve).

## Measured serving rates

<!-- live -->
Tokens per second with 64 people asking at once, then dollars per million answer tokens at the card's price of Jan 1, 16:03 UTC. An empty cell was not timed: the model does not fit that card, or we did not run it there.

| GPU | Rent now | gpt-oss-20b (MXFP4) | gpt-oss-120b (MXFP4) | Qwen3 8B (FP8) | Qwen3 32B (4-bit AWQ) | Qwen4-35B-A3B (FP8) | Muse Glimmer 1.5 30B (NVFP4) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **H100 SXM** | [$1.48/hr](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [5,027](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.082](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [2,263](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-120b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.182](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [5,699](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.072](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,788](https://fastgpu.co/llm-tokens-per-second?model=qwen3-32b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.230](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,472](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.118](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [2,417](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.170](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |
| **RTX PRO 6000** | [$1.14/hr](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [4,821](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.066](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [2,038](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-120b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.155](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,338](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.095](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,118](https://fastgpu.co/llm-tokens-per-second?model=qwen3-32b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.283](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,808](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.175](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,883](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.168](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |
| **RTX 5090** | [$0.45/hr](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [4,430](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.028](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  | [3,283](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.038](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [599](https://fastgpu.co/llm-tokens-per-second?model=qwen3-32b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.209](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  | [1,468](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.085](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |
| **A100 80GB** | [$0.35/hr](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [3,261](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.030](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [1,451](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-120b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.067](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [2,094](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.046](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [685](https://fastgpu.co/llm-tokens-per-second?model=qwen3-32b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.142](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  |  |
| **RTX 4090** | [$0.18/hr](https://fastgpu.co/gpus/rtx-4090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) | [2,707](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.018](https://fastgpu.co/gpus/rtx-4090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  | [1,449](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.035](https://fastgpu.co/gpus/rtx-4090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |  |  | [641](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks), [$0.078](https://fastgpu.co/gpus/rtx-4090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) |

### Cheapest card for each model

Of the cards that write the first word within 5 seconds.

- **gpt-oss-20b** (MXFP4): RTX 4090 makes 2,707 tokens per second for 64 people at once, $0.018 per million answer tokens at $0.18/hr from OctaSpace. The quickest was H100 SXM, 5,027 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-20b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **gpt-oss-120b** (MXFP4): A100 80GB makes 1,451 tokens per second for 64 people at once, $0.067 per million answer tokens at $0.35/hr from Clore.ai. The quickest was H100 SXM, 2,263 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=gpt-oss-120b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Qwen3 8B** (FP8): RTX 4090 makes 1,449 tokens per second for 64 people at once, $0.035 per million answer tokens at $0.18/hr from OctaSpace. The quickest was H100 SXM, 5,699 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=qwen3-8b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Qwen3 32B** (4-bit AWQ): A100 80GB makes 685 tokens per second for 64 people at once, $0.142 per million answer tokens at $0.35/hr from Clore.ai. The quickest was H100 SXM, 1,788 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=qwen3-32b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Qwen4-35B-A3B** (FP8): H100 SXM makes 3,472 tokens per second for 64 people at once, $0.118 per million answer tokens at $1.48/hr from OctaSpace. [Every card](https://fastgpu.co/llm-tokens-per-second?model=qwen4-35b-a3b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
- **Muse Glimmer 1.5 30B** (NVFP4): RTX 4090 makes 641 tokens per second for 64 people at once, $0.078 per million answer tokens at $0.18/hr from OctaSpace. The quickest was H100 SXM, 2,417 tokens per second. [Every card](https://fastgpu.co/llm-tokens-per-second?model=muse-glimmer-1-5-30b&utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
<!-- /live -->

**[Pick your model and load, and rent a card](https://fastgpu.co/llm-tokens-per-second?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)** · [Set a free GPU price-drop alert](https://fastgpu.co/alerts?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) · [Embed live GPU cost widgets & SVG badges](https://fastgpu.co/embed?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) · [Q1 2027 GPU Procurement Pack & 15-GPU Slack Alerts](https://fastgpu.co/gpu-buyer-pack?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) · [Hugging Face dataset](https://huggingface.co/datasets/fastgpu/llm-serving-gpu-benchmarks) · [Hugging Face Space](https://huggingface.co/spaces/fastgpu/llm-tokens-per-second-by-gpu) · [Zenodo DOI 10.5281/zenodo.25646179](https://doi.org/10.5281/zenodo.25646179)

[![H100 SXM live price](https://fastgpu.co/badge/gpu/h100-sxm.svg)](https://fastgpu.co/gpus/h100-sxm?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
[![RTX PRO 6000 live price](https://fastgpu.co/badge/gpu/rtx-pro-6000.svg)](https://fastgpu.co/gpus/rtx-pro-6000?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
[![RTX 5090 live price](https://fastgpu.co/badge/gpu/rtx-5090.svg)](https://fastgpu.co/gpus/rtx-5090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
[![A100 80GB live price](https://fastgpu.co/badge/gpu/a100-80gb.svg)](https://fastgpu.co/gpus/a100-80gb?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)
[![RTX 4090 live price](https://fastgpu.co/badge/gpu/rtx-4090.svg)](https://fastgpu.co/gpus/rtx-4090?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks)

**Run one yourself:** rent a GPU with [vLLM, an API for many people](https://fastgpu.co/one-click-gpu-setups?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks#vllm), or with [Open WebUI and Ollama, a private chat page](https://fastgpu.co/one-click-gpu-setups?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks#open-webui), already installed. The Open WebUI start script is [open](https://github.com/founden-bot/runpod-templates).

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

## January 2027 self-hosting & batch GPU cost guides

Live-priced breakdowns pairing these hardware vLLM runs and published ASR/OCR speeds with current cloud and bare-metal GPU rates:

- [Q1 2027 LLM API vs. Cloud & Bare-Metal GPU Break-Even (Interactive HF Space)](https://huggingface.co/spaces/fastgpu/llm-inference-cost-calculator) - enter your model, monthly token volume, and current API $/1M rate to calculate exact Q1 break-even and compare hourly vs. flat monthly bare-metal GPU servers
- [Bare-Metal Monthly GPU Servers Compared](https://fastgpu.co/bare-metal-gpu?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) - live flat monthly single-tenant GPU rates (H100 PCIe, RTX PRO 6000 96GB, A100 80GB, RTX 5090, RTX 4090)
- [Self-Hosting gpt-oss-20b & gpt-oss-120b: RunPod vs Vast.ai vs Vultr](https://fastgpu.co/blog/self-hosting-gpt-oss-20b-120b-cloud-gpu-cost-2027?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) - 32 timed vLLM runs, A100 80GB vs RTX PRO 6000 KV-cache ceilings, and API break-even math
- [Self-Hosting Muse Glimmer 1.5 30B: RunPod vs Vast.ai vs Vultr](https://fastgpu.co/blog/self-hosting-muse-glimmer-1-5-30b-cloud-gpu-cost-2027?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) - NVFP4 vLLM & 4-bit llama.cpp speeds across RTX 4090, RTX 5090, RTX PRO 6000, and H100 SXM
- [Audio Transcription Cost on a Rented GPU (Whisper & Parakeet)](https://fastgpu.co/transcription-cost?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) and [OCR Cost per Page (PaddleOCR-VL)](https://fastgpu.co/ocr-cost?utm_source=github&utm_medium=readme&utm_campaign=llm-serving-gpu-benchmarks) - live GPU costs vs OpenAI, AssemblyAI, Deepgram, Google Document AI, Textract, and Mistral

<!-- vram-benchmark-2027 -->
## Jan 2027 Live Cloud GPU $/GB-VRAM/hr & Bandwidth-per-Dollar Reference

For memory-bandwidth-bound LLM decode and KV-cache sizing, compare live `$/GB-VRAM/hr` and `GB/s per $/hr` across 69 clouds ([live matrix](https://fastgpu.co/gpu-pricing?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) | [Open in Colab](https://colab.research.google.com/github/founden-bot/fastgpu-cloud-gpu-prices/blob/main/notebooks/2027_vram_price_and_h100_a100_4090_picker.ipynb)):

- **RTX 4090 (24 GB, 1,008 GB/s):** [$0.17/hr on Packet.ai](https://fastgpu.co/providers/packet/rtx-4090?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) ($0.0071/GB-hr) | [$0.31/hr on Vast.ai](https://fastgpu.co/providers/vast/rtx-4090?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) | [$0.34/hr on RunPod](https://fastgpu.co/providers/runpod/rtx-4090?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027)
- **RTX 5090 (32 GB, 1,792 GB/s):** [$0.27/hr on Packet.ai](https://fastgpu.co/providers/packet/rtx-5090?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) (6,637 GB/s/$) | [$0.69/hr on RunPod](https://fastgpu.co/providers/runpod/rtx-5090?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027)
- **A100 80GB (2,039 GB/s):** [$0.79/hr on Packet.ai](https://fastgpu.co/providers/packet/a100-80gb?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) | [$0.87/hr on Vast.ai](https://fastgpu.co/providers/vast/a100-80gb?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) | [Vultr $300 free credit (125 hrs)](https://fastgpu.co/providers/vultr/a100-80gb?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027)
- **H100 PCIe (80 GB):** [$1.99/hr on RunPod](https://fastgpu.co/providers/runpod/h100-pcie?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) (#1 lowest on-demand + $10 Google sign-up bonus)
- **H100 SXM (80 GB, 3,350 GB/s):** [$1.74/hr on Vast.ai](https://fastgpu.co/providers/vast/h100-sxm?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027) | [$2.69/hr on RunPod](https://fastgpu.co/providers/runpod/h100-sxm?utm_source=github&utm_medium=llm-serving-benchmarks&utm_campaign=vram-price-2027)

Some of the links are from our partners. We might earn a commission if you click one.
<!-- /vram-benchmark-2027 -->
