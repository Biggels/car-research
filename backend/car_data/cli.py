import asyncio
import argparse
from car_data.db.database import get_engine
from car_data.db.models import Base
from car_data.collect.epa_collector import EPACollector
from car_data.collect.nhtsa_enricher import NHTSAEnricher
from car_data.collect.iihs import IIHSLoader
from car_data.collect.specs_loader import SpecsLoader
from car_data.collect.msrp_loader import MSRPLoader

# Target vehicles for our focused dataset
# Model names are patterns that will fuzzy-match EPA's naming conventions
TARGET_VEHICLES = {
    "compact_suv": [
        ("Toyota", "RAV4"),
        ("Honda", "CR-V"),
        ("Mazda", "CX-5"),
        ("Mazda", "CX-30"),
        ("Subaru", "Forester"),
        ("Subaru", "Crosstrek"),
        ("Hyundai", "Tucson"),
        ("Hyundai", "Kona"),
        ("Kia", "Sportage"),
        ("Kia", "Seltos"),
        ("Ford", "Escape"),
        ("Ford", "Bronco Sport"),
        ("Chevrolet", "Equinox"),
        ("Chevrolet", "Trax"),
        ("Nissan", "Rogue"),
        ("Nissan", "Kicks"),
        ("Volkswagen", "Tiguan"),
        ("Volkswagen", "Taos"),
    ],
    "hatchback": [
        ("Toyota", "Corolla"),  # Will match "Corolla Hatchback" variants
        ("Honda", "Civic"),     # Will match "Civic 5Dr" etc
        ("Mazda", "3"),         # Will match "3 5-Door" etc
        ("Volkswagen", "Golf"),
        ("Volkswagen", "GTI"),
        ("Hyundai", "Elantra"),
        ("Hyundai", "Veloster"),
        ("Kia", "Forte"),
        ("Subaru", "Impreza"),
    ]
}


async def collect_epa(years: list[int]):
    engine = get_engine()
    Base.metadata.create_all(engine)
    collector = EPACollector(engine)

    total = 0
    for category, vehicles in TARGET_VEHICLES.items():
        print(f"\nCollecting {category}...")
        for make, model in vehicles:
            for year in years:
                try:
                    # Use fuzzy matching to handle EPA's model naming variations
                    count = await collector.collect_vehicle_fuzzy(year, make, model)
                    print(f"  {year} {make} {model}: {count} trims")
                    total += count
                except Exception as e:
                    print(f"  {year} {make} {model}: Error - {e}")

    print(f"\nTotal vehicles collected: {total}")


async def enrich_nhtsa():
    engine = get_engine()
    enricher = NHTSAEnricher(engine)
    count = await enricher.enrich_all()
    print(f"Enriched {count} vehicles with NHTSA ratings")


def load_iihs():
    engine = get_engine()
    loader = IIHSLoader(engine)
    count = loader.load_from_json()
    print(f"Loaded {count} IIHS ratings")


def load_specs():
    engine = get_engine()
    loader = SpecsLoader(engine)
    count = loader.load_from_json()
    print(f"Loaded {count} vehicle specs")


def load_msrp():
    engine = get_engine()
    loader = MSRPLoader(engine)
    count = loader.load_from_json()
    print(f"Loaded {count} MSRP prices")


def main():
    parser = argparse.ArgumentParser(description="Car data collection CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # collect command
    collect_parser = subparsers.add_parser("collect", help="Collect data from EPA")
    collect_parser.add_argument("--years", type=int, nargs="+", default=[2023, 2024, 2025])

    # enrich command
    subparsers.add_parser("enrich-nhtsa", help="Add NHTSA safety ratings")

    # iihs command
    subparsers.add_parser("load-iihs", help="Load IIHS ratings from JSON")

    # specs command
    subparsers.add_parser("load-specs", help="Load vehicle specs from JSON")

    # msrp command
    subparsers.add_parser("load-msrp", help="Load MSRP prices from JSON")

    # all command
    all_parser = subparsers.add_parser("all", help="Run all collection steps")
    all_parser.add_argument("--years", type=int, nargs="+", default=[2023, 2024, 2025])

    args = parser.parse_args()

    if args.command == "collect":
        asyncio.run(collect_epa(args.years))
    elif args.command == "enrich-nhtsa":
        asyncio.run(enrich_nhtsa())
    elif args.command == "load-iihs":
        load_iihs()
    elif args.command == "load-specs":
        load_specs()
    elif args.command == "load-msrp":
        load_msrp()
    elif args.command == "all":
        asyncio.run(collect_epa(args.years))
        asyncio.run(enrich_nhtsa())
        load_iihs()
        load_specs()
        load_msrp()


if __name__ == "__main__":
    main()
