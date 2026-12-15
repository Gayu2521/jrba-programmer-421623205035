import argparse
import csv
import json
import os
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Gemini), checked by me
def load_bookings(path):
    """Read bookings CSV, returning (Hub of valid parcels, list of rejected row dicts)."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1:
                continue  # skip header
            if not row or all(cell.strip() == "" for cell in row):
                continue  # skip empty lines without rejecting, while keeping line count

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append({
                    "line": line_no,
                    "reason": f"Expected 5 columns, got {len(cleaned)}",
                })
                continue

            parcel_id, sender, destination, weight_str, service = cleaned
            try:
                weight_kg = float(weight_str)
            except ValueError:
                rejected.append({
                    "line": line_no,
                    "reason": f"Invalid weight: '{weight_str}'",
                })
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as err:
                rejected.append({
                    "line": line_no,
                    "reason": str(err),
                })

    return hub, rejected


# AI-assisted (Gemini), checked by me
def _load_roads(roads_path):
    """Read roads CSV and return an undirected graph dictionary."""
    rows = []
    with open(roads_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for line_no, row in enumerate(reader, start=1):
            if line_no == 1 or not row:
                continue
            cleaned = [cell.strip() for cell in row]
            if len(cleaned) >= 3:
                rows.append((cleaned[0], cleaned[1], int(cleaned[2])))
    return build_graph(rows)


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """CLI entry point for Vaigai Parcel Service."""
    parser = argparse.ArgumentParser(
        prog="vps.py",
        description="Vaigai Parcel Service (VPS) command-line tool",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. summary command
    summary_parser = subparsers.add_parser("summary", help="Print booking summary")
    summary_parser.add_argument("bookings_csv", help="Path to bookings CSV file")

    # 2. export command
    export_parser = subparsers.add_parser("export", help="Export valid bookings to JSON")
    export_parser.add_argument("bookings_csv", help="Path to bookings CSV file")
    export_parser.add_argument("output_json", help="Path to output JSON file")

    # 3. route command
    route_parser = subparsers.add_parser("route", help="Find shortest van route")
    route_parser.add_argument("origin", help="Starting town")
    route_parser.add_argument("destination", help="Destination town")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="Path to roads CSV file (default: data/roads.csv)",
    )

    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            hub, rejected = load_bookings(args.bookings_csv)
            service_counts = {"express": 0, "fragile": 0, "standard": 0}
            for parcel in hub:
                service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

            by_service_str = ", ".join(
                f"{srv}={service_counts[srv]}" for srv in sorted(service_counts)
            )
            print(f"Valid bookings: {len(hub)}")
            print(f"Rejected rows: {len(rejected)}")
            print(f"Total charge: Rs {hub.total_revenue()}")
            print(f"By service: {by_service_str}")
            return 0

        elif args.command == "export":
            hub, rejected = load_bookings(args.bookings_csv)
            out_dir = os.path.dirname(args.output_json)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            payload = {
                "valid_count": len(hub),
                "rejected": rejected,
                "total_charge": hub.total_revenue(),
                "parcels": [p.to_dict() for p in hub],
            }
            with open(args.output_json, mode="w", encoding="utf-8") as out_f:
                json.dump(payload, out_f, indent=2)

            print(f"Wrote {args.output_json} ({len(hub)} parcels)")
            return 0

        elif args.command == "route":
            graph = _load_roads(args.roads)
            total_km, path = shortest_route(graph, args.origin, args.destination)
            if total_km is None:
                print(f"No route from {args.origin} to {args.destination}")
            else:
                print(f"{' -> '.join(path)} ({total_km} km)")
            return 0

    except FileNotFoundError as err:
        missing_path = err.filename if err.filename else "unknown"
        print(f"Error: file not found: {missing_path}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
