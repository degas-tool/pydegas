"""Prints where the installed pydegas comes from: PyPI or the archive (libs/pydegas)."""

import importlib.metadata
import json


dist = importlib.metadata.distribution("pydegas")
direct_url = dist.read_text("direct_url.json")
if direct_url is None:
    print(f"pydegas {dist.version} from PyPI")
else:
    print(f"pydegas {dist.version} from {json.loads(direct_url)['url']}")
