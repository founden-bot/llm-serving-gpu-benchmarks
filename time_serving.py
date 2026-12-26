"""Runs on a rented machine: serve each model with vLLM, load it, write one line of JSON per load.

    python3 time_serving.py '[["Qwen/Qwen3-8B-FP8", [], [1, 16, 64, 256]], ...]'

Every request sends 1,024 random tokens and gets exactly 512 back (--ignore-eos), so no two requests share a prompt and
no answer ends early. "Users" is how many requests are open at once. Speculative decoding and the prefix cache are off:
random text can be neither guessed ahead nor reused, so leaving them on would time something no visitor would see.
A load that would take over four minutes at the speed already reached is skipped and written down as skipped.
"""
import glob
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request

OUT = "/root/out"
IN_TOKENS, OUT_TOKENS = 1024, 512
PROMPTS = {1: 5, 16: 48, 64: 192, 256: 512}
RUNS = json.loads(sys.argv[1])
os.makedirs(OUT, exist_ok=True)
T0 = time.time()


def emit(d):
    d["t"] = round(time.time() - T0)
    with open(f"{OUT}/results.jsonl", "a") as f:
        f.write(json.dumps(d) + "\n")


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, shell=True).stdout.strip()


ready = {}


def download_all():
    from huggingface_hub import snapshot_download
    for model, *_ in RUNS:
        for attempt in range(3):
            try:
                t = time.time()
                snapshot_download(model, ignore_patterns=["*.gguf", "original/*", "metal/*", "*.pth", "consolidated*"])
                ready[model] = round(time.time() - t)
                break
            except Exception as e:  # noqa: BLE001
                ready.setdefault("error:" + model, repr(e)[:200])
        else:
            ready[model] = None


def up(proc, limit):
    end = time.time() + limit
    while time.time() < end:
        if proc.poll() is not None:
            return False
        try:
            if urllib.request.urlopen("http://127.0.0.1:8100/health", timeout=3).status == 200:
                return True
        except Exception:  # noqa: BLE001
            time.sleep(1)
    return False


class Watts(threading.Thread):
    """The card's own power reading, twice a second, while a load runs."""

    def __init__(self):
        super().__init__(daemon=True)
        self.on, self.seen = True, []

    def run(self):
        while self.on:
            try:
                self.seen.append(float(sh("nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits").split()[0]))
            except Exception:  # noqa: BLE001
                pass
            time.sleep(0.5)

    def end(self):
        self.on = False
        mid = self.seen[len(self.seen) // 5: -max(1, len(self.seen) // 5)] or self.seen
        return round(sum(mid) / len(mid)) if mid else None


def bench(model, users, prompts, seed, trust):
    d = f"{OUT}/bench"
    os.makedirs(d, exist_ok=True)
    name = f"{model.replace('/', '_')}-{users}-{seed}.json"
    r = subprocess.run(
        ["vllm", "bench", "serve", "--backend", "vllm", "--host", "127.0.0.1", "--port", "8100", "--endpoint", "/v1/completions", "--model", model,
         "--dataset-name", "random", "--random-input-len", str(IN_TOKENS), "--random-output-len", str(OUT_TOKENS), "--ignore-eos",
         "--max-concurrency", str(users), "--num-prompts", str(prompts), "--seed", str(seed), "--save-result", "--result-dir", d, "--result-filename", name]
        + (["--trust-remote-code"] if trust else []), capture_output=True, text=True, timeout=600)
    if not os.path.exists(f"{d}/{name}"):
        raise RuntimeError((r.stderr or r.stdout)[-400:])
    j = json.load(open(f"{d}/{name}"))
    return {
        "users": users, "requests": j["completed"], "failed": j.get("failed", 0), "seconds": round(j["duration"], 2),
        "in_tokens": j["total_input_tokens"], "out_tokens": j["total_output_tokens"], "out_tok_s": round(j["output_throughput"], 1),
        "ttft_ms": round(j["median_ttft_ms"]), "ms_per_token": round(j["median_tpot_ms"], 2),
    }


import torch  # noqa: E402
import vllm  # noqa: E402

emit({"card": torch.cuda.get_device_name(0), "smi": sh("nvidia-smi --query-gpu=name,memory.total,driver_version,power.limit --format=csv,noheader"), "cpu": sh("lscpu | grep 'Model name' | head -1 | cut -d: -f2"),
      "cores": os.cpu_count(), "ram_gb": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9), "vllm": vllm.__version__, "torch": torch.__version__})
threading.Thread(target=download_all, daemon=True).start()

for model, extra, loads in RUNS:
    while model not in ready:
        time.sleep(1)
    if ready[model] is None:
        emit({"model": model, "error": "download failed: " + str(ready.get("error:" + model))})
        continue
    trust = "--trust-remote-code" in extra
    t = time.time()
    log = f"{OUT}/serve-{model.replace('/', '_')}.log"
    p = subprocess.Popen(["vllm", "serve", model, "--host", "127.0.0.1", "--port", "8100", "--max-model-len", "4096", "--max-num-seqs", "256", "--no-enable-prefix-caching", *extra],
                         stdout=open(log, "w"), stderr=subprocess.STDOUT, start_new_session=True)
    try:
        if not up(p, 600):
            emit({"model": model, "error": "did not start", "log": sh(f"grep -iE 'error|memory' {log} | tail -4")[-700:]})
            continue
        load_s = round(time.time() - t)
        bench(model, 8, 8, 99, trust)  # warm-up, not kept
        used = sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
        speed = 0
        for users in loads:
            if users >= 64 and speed and PROMPTS[users] * OUT_TOKENS / speed > 240:
                emit({"model": model, "users": users, "skipped": "over four minutes at the speed already reached", "reached_tok_s": speed})
                break
            w = Watts()
            w.start()
            r = bench(model, users, PROMPTS[users], 1000 + users, trust)
            r["watts"] = w.end()
            speed = r["out_tok_s"]
            emit({"model": model, "extra": extra, "start_s": load_s, "download_s": ready[model], "used_mib": int(used or 0), **r})
        kv = sh(f"grep -iE 'KV cache size|maximum concurrency' {log} | tail -2")
        emit({"model": model, "note": kv[-300:]})
    except Exception as e:  # noqa: BLE001
        emit({"model": model, "error": repr(e)[-400:]})
    finally:
        if p.poll() is None:
            sh(f"kill -- -{os.getpgid(p.pid)} 2>/dev/null")
        sh("pkill -9 -f 'vllm serve' 2>/dev/null; sleep 3")
        for _ in range(30):
            if int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits") or 0) < 1500:
                break
            time.sleep(1)
emit({"finished": True})
