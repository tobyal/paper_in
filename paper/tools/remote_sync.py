"""Compatibility entry; the maintained receiver is ../sync_paper_server.py."""
from pathlib import Path
import runpy, sys
_receiver = runpy.run_path(str(Path(__file__).resolve().parents[1]/"sync_paper_server.py"))
Sync = _receiver["Sync"]
if __name__ == "__main__":
    sys.exit(_receiver["main"]())
