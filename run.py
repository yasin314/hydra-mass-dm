#!/usr/bin/env python3
"""Entry point for the bot."""

import sys
from pathlib import Path

if __name__ == "__main__":
    # Ensure we're in the right directory
    sys.path.insert(0, str(Path(__file__).parent))

    from main import main
    import asyncio

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped.")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
