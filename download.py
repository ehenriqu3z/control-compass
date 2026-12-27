"""Download the NIST SP 800-53 Rev. 5 control catalog."""

from pathlib import Path
from urllib.request import urlopen

# Pinned to one commit so everyone gets the same file (release 5.2.0),
# even after NIST publishes an update.
COMMIT = "5006f18c8047643eaa70e35dd0d20a58bcc41856"
URL = (
    f"https://raw.githubusercontent.com/usnistgov/oscal-content/{COMMIT}"
    "/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json"
)
CATALOG_PATH = Path(__file__).parent / "data" / "catalog.json"


if __name__ == "__main__":
    CATALOG_PATH.parent.mkdir(exist_ok=True)
    with urlopen(URL, timeout=60) as response:
        CATALOG_PATH.write_bytes(response.read())
    print(f"Saved {CATALOG_PATH}")
