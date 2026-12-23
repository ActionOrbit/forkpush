"""Download just the pinned MIT MCube example. Never overwrite an unexpected file."""

import time
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
URL = (
    "https://raw.githubusercontent.com/mcubelab/push-est-public/"
    "334c7a1fa48ca5bbf9c22b87600a7681756f0915/catkin_ws/src/"
    "pnpush_planning/src/analyze/matlab/"
    "motion_surface=plywood_shape=hex_a=0_v=150_i=1.000_s=0.000_t=-0.349.json"
)
EXPECTED = "a1bb50b2f6efcf08084515ced01c50eedbd9b84ae7b792dad1e51dc64b1f35b3"


def main():
    dest = ROOT / "data" / "hex.json"
    if dest.exists():
        payload = dest.read_bytes()
    else:
        for attempt in range(3):
            try:
                with urlopen(URL, timeout=30) as response:
                    payload = response.read()
                break
            except OSError:
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
    if sha256(payload).hexdigest() != EXPECTED:
        raise SystemExit(
            "Unexpected SHA-256 for MIT example. Check data/hex.json and the pinned upstream revision."
        )
    if not dest.exists():
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes(payload)
    print("Verified MIT MCube example (SHA-256)", EXPECTED)


if __name__ == "__main__":
    main()
