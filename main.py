import sys
from stats import StationStats


def get_filepath() -> str:
    if len(sys.argv) < 2:
        print("Не правильный путь", file=sys.stderr)
        sys.exit(1)
    else:
        return sys.argv[1]


def collect_stats(file_object) -> dict[str, StationStats]:
    stats: dict[str, StationStats] = {}

    for line in file_object:
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue

        station, temperature_str = line.split(";", 1)
        temperature = float(temperature_str)

        if station in stats:
            stats[station].update(temperature)
        else:
            st = StationStats()
            st.update(temperature)
            stats[station] = st

    return stats


def print_sort_stats(stats: dict[str, StationStats]) -> None:
    for station in sorted(stats.keys()):
        print(f"{station};{stats[station]}")


def main() -> None:
    filepath = get_filepath()
    with open(filepath, "r", encoding="utf-8") as file:
        stats = collect_stats(file)
    print_sort_stats(stats)

if __name__ == '__main__':
    main()