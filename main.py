import os
import sys
from concurrent.futures import ProcessPoolExecutor
from stats import StationStats


def get_filepath() -> str:
    if len(sys.argv) < 2:
        print("Не правильный путь", file=sys.stderr)
        sys.exit(1)
    else:
        return sys.argv[1]


def get_chunks(filepath: str, num_chunks: int) -> list[tuple[str, int, int]]:
    file_size = os.path.getsize(filepath)
    if file_size == 0:
        return []

    chunk_size = file_size // num_chunks
    if chunk_size == 0:
        return [(filepath, 0, file_size)]

    chunks: list[tuple[str, int, int]] = []
    with open(filepath, "rb") as f:
        start = 0
        for i in range(num_chunks):
            if i == num_chunks - 1:
                end = file_size
            else:
                end = min(start + chunk_size, file_size)
                f.seek(end)
                f.readline()
                end = f.tell()

            chunks.append((filepath, start, end))
            start = end
            if start >= file_size:
                break

    return chunks


def process_chunk(args: tuple[str, int, int]) -> dict[bytes, StationStats]:
    filepath, start, end = args
    stats: dict[bytes, StationStats] = {}
    get_stat = stats.get

    with open(filepath, "rb") as f:
        f.seek(start)
        pos = start
        while pos < end:
            line = f.readline()
            if not line:
                break
            pos += len(line)

            station, temperature_bytes = line.split(b";", 1)
            temperature = float(temperature_bytes)

            st = get_stat(station)
            if st is not None:
                st.update(temperature)
            else:
                st = StationStats()
                st.update(temperature)
                stats[station] = st

    return stats


def collect_stats_parallel(filepath: str) -> dict[bytes, StationStats]:
    num_workers = os.cpu_count() or 1
    chunks = get_chunks(filepath, num_workers)

    if len(chunks) <= 1:
        return process_chunk(chunks[0]) if chunks else {}

    total_stats: dict[bytes, StationStats] = {}
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        for partial_stats in executor.map(process_chunk, chunks):
            for station, st in partial_stats.items():
                if station in total_stats:
                    total_stats[station].merge(st)
                else:
                    total_stats[station] = st

    return total_stats


def print_sort_stats(stats: dict[bytes, StationStats]) -> None:
    decoded_stats = {
        station.decode("utf-8"): st for station, st in stats.items()
    }
    for station in sorted(decoded_stats.keys()):
        print(f"{station};{decoded_stats[station]}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    filepath = get_filepath()
    stats = collect_stats_parallel(filepath)
    print_sort_stats(stats)


if __name__ == '__main__':
    main()