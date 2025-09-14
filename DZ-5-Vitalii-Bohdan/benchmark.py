
# benchmark.py
import timeit, os, json
from search_algorithms import kmp_search, rk_search, bm_horspool_search

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
files = ["стаття 1.txt", "стаття 2.txt"]

# Choose one existing and one missing pattern per the assignment
patterns = {
    "стаття 1.txt": {
        "existing": "алгоритмів пошуку",
        "missing": "несуществующий шаблон 123"
    },
    "стаття 2.txt": {
        "existing": "рекомендаційної системи",
        "missing": "вигаданий запит 987"
    }
}

def load_text(fname):
    with open(os.path.join(DATA_DIR, fname), "r", encoding="utf-8") as f:
        return f.read()

def run_one(alg_fn, text, pat, number=100):
    timer = timeit.Timer(lambda: alg_fn(text, pat))
    t = min(timer.repeat(repeat=5, number=number))
    return t / number  # average per run

def main():
    results = []
    for fname in files:
        text = load_text(fname)
        for kind in ["existing", "missing"]:
            pat = patterns[fname][kind]
            for alg_name, fn in [
                ("Boyer-Moore (Horspool)", bm_horspool_search),
                ("Knuth-Morris-Pratt", kmp_search),
                ("Rabin-Karp", rk_search),
            ]:
                avg = run_one(fn, text, pat, number=200)
                results.append({
                    "file": fname,
                    "pattern_type": kind,
                    "pattern": pat,
                    "algorithm": alg_name,
                    "avg_time_s": avg
                })
    # Save JSON and Markdown table
    out_json = os.path.join(os.path.dirname(__file__), "results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    # Aggregate winners
    by_file_type = {}
    for r in results:
        key = (r["file"], r["pattern_type"])
        by_file_type.setdefault(key, []).append(r)
    winners = []
    for key, rows in by_file_type.items():
        winner = min(rows, key=lambda x: x["avg_time_s"])
        winners.append(winner)

    # Build Markdown report
    import pandas as pd
    df = pd.DataFrame(results)
    md_table = df.pivot_table(index=["file","pattern_type","pattern"],
                              columns="algorithm",
                              values="avg_time_s").reset_index().to_markdown(index=False)

    overall = df.groupby("algorithm")["avg_time_s"].mean().sort_values()

    report = f"""# Порівняння алгоритмів пошуку підрядка (HW-05)

## Файли
- стаття 1.txt
- стаття 2.txt

## Патерни
- Для стаття 1.txt: існуючий — `{patterns['стаття 1.txt']['existing']}`, вигаданий — `{patterns['стаття 1.txt']['missing']}`
- Для стаття 2.txt: існуючий — `{patterns['стаття 2.txt']['existing']}`, вигаданий — `{patterns['стаття 2.txt']['missing']}`

## Результати (середній час, секунди; менше — краще)
{md_table}

## Переможці по кожному випадку
"""
    for w in winners:
        report += f"- {w['file']} / {w['pattern_type']}: **{w['algorithm']}** ({w['avg_time_s']:.6f} s)\n"

    report += "\n## Загальний підсумок (середній час по всіх запусках)\n"
    for alg, t in overall.items():
        report += f"- **{alg}**: {t:.6f} s\n"

    report += """

### Висновки
- На маленьких/середніх україномовних текстах Boyer–Moore–Horspool часто виграє на відсутніх підрядках завдяки великим стрибкам.
- KMP демонструє стабільний час як для успішних, так і для невдалих пошуків, бо складність лінійна за довжиною тексту.
- Rabin–Karp з єдиним хешем поступається через накладні витрати на хеші та можливі хибні спрацювання, але він добре масштабується для багатопатернового пошуку.

> Примітка: Реалізація Boyer–Moore — варіант Horspool (спрощений варіант сімейства BM).
"""
    with open(os.path.join(os.path.dirname(__file__), "report.md"), "w", encoding="utf-8") as f:
        f.write(report)

if __name__ == "__main__":
    main()
