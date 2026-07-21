#!/usr/bin/env python3
"""Legacy entry point — delegates to ``dub_agent.cli:main``.

Kept for backward compatibility. Prefer::

    python -m dub_agent
    yt-dub
"""

from dub_agent.cli import main

if __name__ == "__main__":
    main()
