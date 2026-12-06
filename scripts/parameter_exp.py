import argparse
from functools import partial
from statistics import median
from time import perf_counter
import tracemalloc
from accuracy_exp import bloom_acc, cms_acc
from bloom_filter import BloomFilter
from count_min import CountMinSketch
from ground_truth import ground_truth
from load_stream import load_stream

def process_stream(file_path, sketch):
    rows = 0
    if isinstance(sketch, BloomFilter):
        for title, _ in load_stream(file_path):
            sketch.add(title)
            rows += 1
    else:
        for title, count in load_stream(file_path):
            sketch.update(title, count)
            rows += 1
    return rows

def measure_time(file_path, make_sketch):
    sketch = make_sketch()
    start = perf_counter()
    rows = process_stream(file_path, sketch)
    return rows, perf_counter() - start

def measure_peak(file_path, make_sketch):
    tracemalloc.start()
    try:
        sketch = make_sketch()
        process_stream(file_path, sketch)
        return tracemalloc.get_traced_memory()[1] / 1024
    finally:
        tracemalloc.stop()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file_path", help="TSV 파일 경로")
    args = parser.parse_args()

    bloom_cases = [
        (f"Bloom size={size:,}, hashes=5", partial(BloomFilter, size, 5))
        for size in (500_000, 1_000_000, 2_000_000)
    ]
    cms_cases = [
        (f"CMS width={width:,}, depth=4", partial(CountMinSketch, width, 4))
        for width in (10_000, 20_000, 40_000)
    ]
    cases = bloom_cases + cms_cases
    timings = {label: [] for label, _ in cases}
    expected_rows = sum(1 for _ in load_stream(args.file_path))

    # Rotate the run order so each round starts with a different configuration.
    for round_number in range(3):
        offset = 2 * round_number
        for label, make_sketch in cases[offset:] + cases[:offset]:
            rows, elapsed = measure_time(args.file_path, make_sketch)
            if rows != expected_rows:
                raise RuntimeError(f"Expected {expected_rows:,} rows, got {rows:,}")
            timings[label].append(elapsed)
        print(f"시간 측정 {round_number + 1}/3 완료", flush=True)

    print(f"\n처리한 행: {expected_rows:,}")
    for label, _ in cases:
        trials = timings[label]
        seconds = median(trials)
        trial_summary = ", ".join(f"{value:.3f}" for value in trials)
        print(f"{label} | {trial_summary}초 | 중앙값 {seconds:.3f}초 | "
              f"{expected_rows / seconds:,.0f}행/초")

    print("\n최대 추적 메모리", flush=True)
    for label, make_sketch in cases:
        peak = measure_peak(args.file_path, make_sketch)
        print(f"{label} | {peak:,.2f} KiB", flush=True)

    seen_pages, page_counts = ground_truth(args.file_path)
    print("\n정확도", flush=True)
    for label, make_sketch in bloom_cases:
        bloom = make_sketch()
        process_stream(args.file_path, bloom)
        false_positives, tested = bloom_acc(bloom, seen_pages)
        print(f"{label} | {false_positives:,}/{tested:,} ({false_positives / tested:.2%})", flush=True)

    for label, make_sketch in cms_cases:
        cms = make_sketch()
        process_stream(args.file_path, cms)
        mean_error, median_error = cms_acc(cms, page_counts)
        print(f"{label} | 평균 {mean_error:,.2f}% | 중앙값 {median_error:,.2f}%", flush=True)


if __name__ == "__main__":
    main()
