# HW 7

Qwen2.5-0.5B-Instruct Q4_K_M, llama.cpp b13171, Apple M3 Pro 36 GiB. CPU (-ngl 0) и Metal (-ngl 99), temperature=0, три повтора. Вход: 100/3000 токенов; выход: 128/512; конкурентность: 1/2/3.

```bash
pip install -r requirements.txt
python benchmark.py --server PATH_TO_LLAMA_SERVER --model PATH_TO_GGUF
```

results/summary.csv — средние, медианы, p50/p95 и RSS; raw.csv — запросы; metadata.json — параметры и hash модели.

Длинный вход увеличил медиану TTFT: CPU 193 →5272 ms, Metal 33 →610 ms. При конкурентности 3 throughput: CPU 195, Metal 402 токенов/s. Кеш сократил TTFT длинного входа с 3922 до 14–21 ms на CPU и с 695 до 12–17 ms на Metal. Первый повтор кеша холодный, следующие тёплые.
Замеры сделаны при работающем Docker; p95 по небольшой выборке нестабилен. RSS не включает всю память GPU.
