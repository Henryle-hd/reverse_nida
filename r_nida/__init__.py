import csv
import datetime
import functools
import os
from typing import Dict, List, Optional

__all__ = [
    "LocationLookup",
    "NidaParser",
    "NidaService",
    "get_basic_info",
    "age",
    "get_coordinates",
    "get_census",
]


def age(birthdate: str, today: Optional[datetime.date] = None) -> Optional[int]:
    """Whole years from birthdate (YYYY-MM-DD) to today: current year minus birth year,
    less one if this year's birthday has not come yet. None for an invalid date."""
    try:
        born = datetime.date.fromisoformat(birthdate)
    except (TypeError, ValueError):
        return None
    today = today or datetime.date.today()
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


FIELDS = ["REGION", "REGIONCODE", "DISTRICT", "DISTRICTCODE", "WARD", "WARDCODE", "STREET", "PLACES"]


@functools.lru_cache(maxsize=8)
def _load(csv_dir: str) -> Dict[str, List[Dict[str, str]]]:
    """ward code -> its rows (one per street), from every CSV in csv_dir."""
    wards: Dict[str, List[Dict[str, str]]] = {}
    for name in sorted(os.listdir(csv_dir)):
        if not name.endswith(".csv"):
            continue
        with open(os.path.join(csv_dir, name), newline="", encoding="utf-8") as fh:
            rows = csv.reader(fh)
            next(rows, None)
            for row in rows:
                row = [" ".join(v.split()) for v in row[:8]] + [""] * (8 - len(row))
                if row[5].isdigit():
                    wards.setdefault(row[5], []).append(dict(zip(FIELDS, row)))
    return wards


COORDINATES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ward_coordinates.csv")


@functools.lru_cache(maxsize=1)
def _coordinates() -> Dict[str, Dict]:
    """ward code -> {LATITUDE, LONGITUDE, COORDINATE_LEVEL}."""
    with open(COORDINATES_FILE, newline="", encoding="utf-8") as fh:
        return {r["WARDCODE"]: {"LATITUDE": float(r["LATITUDE"]), "LONGITUDE": float(r["LONGITUDE"]),
                                "COORDINATE_LEVEL": r["LEVEL"]} for r in csv.DictReader(fh)}


def get_coordinates(ward_id) -> Optional[Dict]:
    """A ward's point: its own centre (COORDINATE_LEVEL "ward") or, for a ward missing from the
    boundary data, the centre of its district ("district"). None when the district is unknown too."""
    code = str(ward_id).strip()
    known = _coordinates()
    if code in known:
        return dict(known[code])
    district = [v for k, v in known.items() if k[:3] == code[:3]] if len(code) == 5 else []
    if not district:
        return None
    middle = lambda key: round(sorted(v[key] for v in district)[len(district) // 2], 5)
    return {"LATITUDE": middle("LATITUDE"), "LONGITUDE": middle("LONGITUDE"), "COORDINATE_LEVEL": "district"}


CENSUS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ward_census.csv")


@functools.lru_cache(maxsize=1)
def _census() -> Dict[str, Dict]:
    """ward code -> {CONSTITUENCY, WARD_POPULATION, WARD_MALE, WARD_FEMALE, WARD_HOUSEHOLDS}."""
    with open(CENSUS_FILE, newline="", encoding="utf-8") as fh:
        return {r["WARDCODE"]: {"CONSTITUENCY": r["CONSTITUENCY"], "WARD_POPULATION": int(r["POPULATION"]),
                                "WARD_MALE": int(r["MALE"]), "WARD_FEMALE": int(r["FEMALE"]),
                                "WARD_HOUSEHOLDS": int(r["HOUSEHOLDS"])} for r in csv.DictReader(fh)}


def get_census(ward_id) -> Optional[Dict]:
    """A ward's electoral constituency and 2022 census population; None when the ward is not in the census."""
    found = _census().get(str(ward_id).strip())
    return dict(found) if found else None


class LocationLookup:
    """Locate administrative hierarchy using CSV files in `location_files_code`.
    Usage:
        lookup = LocationLookup()
        data = lookup.get_administrative_hierarchy('xxxxx')
    """

    def __init__(self, csv_dir: Optional[str] = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.csv_dir = csv_dir or os.path.join(base_dir, "location_files_code")

    def get_ward(self, ward_id) -> List[Dict[str, str]]:
        """Every row (street) of a ward; empty when the ward code is unknown."""
        return [dict(r) for r in _load(self.csv_dir).get(str(ward_id).strip(), [])]

    def get_administrative_hierarchy(self, ward_id, debug: bool = False) -> Optional[Dict[str, str]]:
        """The ward's first row. For an unknown ward in a known district (first 3 digits),
        the region and district with empty ward fields. None when neither is known."""
        ward_str = str(ward_id).strip()
        rows = self.get_ward(ward_str)
        if rows:
            return rows[0]
        if len(ward_str) == 5:
            for code, district_rows in _load(self.csv_dir).items():
                if code[:3] == ward_str[:3]:
                    row = dict(district_rows[0])
                    row.update(WARD="", WARDCODE="", STREET="", PLACES="")
                    return row
        if debug:
            print(f"No matching ward code {ward_str} found in {self.csv_dir}")
        return None


class NidaParser:
    """Parse NIDA / NIN strings into components.

    Supports dashed format YYYYMMDD-LLLLL-SSSSS-XX and compact YYYYMMDDWWWWWSSSSSXX.
    """

    @staticmethod
    def parse(nida_str: str) -> Dict[str, str]:
        s = str(nida_str).strip()
        if '-' in s:
            parts = s.split('-')
            if len(parts) != 4:
                return {"error": "Invalid dashed format: expected 4 segments"}
            raw_date, ward_number, seq_number, unknown = parts
        else:
            if len(s) < 20:
                return {"error": "Invalid compact format: too short"}
            raw_date = s[0:8]
            ward_number = s[8:13]
            seq_number = s[13:18]
            unknown = s[18:20]

        formatted_date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}"

        return {
            "date": formatted_date,
            "ward_number": ward_number,
            "seq_number": seq_number,
            "unknown": unknown,
        }


class NidaService:
    """High-level service that combines parsing and location lookup.

    Example:
        svc = NidaService()
        svc.get_basic_info('xxxxxxxx-xxxxx-xxxxx-xx')
    """

    def __init__(self, location_lookup: Optional[LocationLookup] = None):
        self.location_lookup = location_lookup or LocationLookup()

    def get_basic_info(self, nida_str: str, debug: bool = False) -> Optional[Dict[str, str]]:
        parse_data = NidaParser.parse(nida_str)
        if parse_data.get("error"):
            if debug:
                print(f"Parse error: {parse_data.get('error')}")
            return None

        ward_id = parse_data.get("ward_number")
        if ward_id is None:
            if debug:
                print("Failed to parse ward number from NIN")
            return None

        location_data = self.location_lookup.get_administrative_hierarchy(ward_id, debug=debug)

        gender = "MALE" if str(parse_data.get("unknown", "")).startswith("2") else "FEMALE"

        result = {"BIRTHDATE": parse_data.get("date"), "AGE": age(parse_data.get("date")), "GENDER": gender}
        if location_data:
            result.update(location_data)
            result.update(get_coordinates(ward_id) or {})
            result.update(get_census(ward_id) or {})

        return result


def get_basic_info(nin: str, csv_dir: Optional[str] = None, debug: bool = False) -> Optional[Dict[str, str]]:
    """Convenience function: parse and lookup by NIN only.

    Parameters:
        nin: the NIN/NIDA string to parse
        csv_dir: optional path to the CSV directory (overrides default)
        debug: enable debug prints

    Returns:
        dict of basic info or None on failure
    """
    lookup = LocationLookup(csv_dir)
    svc = NidaService(location_lookup=lookup)
    return svc.get_basic_info(nin, debug=debug)


if __name__ == "__main__":
    # Demo: use the convenience function
    nin = "xxxxxxxx-xxxxx-xxxxx-xx"
    info = get_basic_info(nin, debug=False)
    print(info)


