"""Explicit, local-only Windows entry point. No model auto-discovery or download."""
import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description="Qury Atlas • optional offline Qwen CPU")
    parser.add_argument("--assets", type=Path, required=True)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--open", action="store_true", help="Serve on loopback and open Atlas")
    actions.add_argument("--serve", action="store_true", help="Serve only on loopback")
    actions.add_argument("--check", action="store_true", help="Verify installation without inference")
    args = parser.parse_args()
    if os.name != "nt" or not sys.flags.isolated or sys.version_info < (3,11):
        parser.error("Windows, Python 3.11+ and python -I -B are required")
    if (os.environ.get("ATLAS_PILOT","0") not in ("","0") or os.getenv("ATLAS_ORIGIN")
            or os.getenv("ATLAS_CONNECTIONS") or os.getenv("ATLAS_DISABLE_LOCAL","0") not in ("","0")):
        parser.error("Use a local instance without other providers or pilot settings")
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    import atlas
    import generation
    import qwen_cpu
    assets = args.assets.absolute()
    if (len(assets.drive)!=2 or assets.is_relative_to(root)
            or assets.is_relative_to(atlas.DATA) or atlas.DATA.is_relative_to(assets)):
        parser.error("Choose a separate local assets directory outside the code and data")
    try:
        runtime = qwen_cpu.Runtime(assets)
        if args.check and not generation.q_status(runtime)["ready"]:
            raise RuntimeError
    except (RuntimeError, OSError, ValueError):
        parser.exit(1, "Qwen unavailable. Check the three asset hashes, Docker Desktop, local image and memory.\n")
    if args.check:
        print("Qwen CPU ready for owner preview. No model invocation.")
        return
    sys.argv = [sys.argv[0], "--open" if args.open else "--serve"]
    try:
        atlas.main(runtime)
    except (atlas.Problem, OSError, ValueError):
        parser.exit(1, "Local start failed. Check the port and data directory. No other instance was stopped.\n")


if __name__ == "__main__":
    main()
