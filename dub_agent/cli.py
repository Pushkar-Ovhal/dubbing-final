#!/usr/bin/env python3
"""Thin CLI adapter — parse arguments and delegate to the pipeline."""

import argparse
import asyncio
import shutil

from dub_agent.models import TEMP_DIR
from dub_agent.pipeline import run_pipeline
from dub_agent.ui import console


def main() -> None:
    """Entry point: parse CLI args, clean temp dir, and run the pipeline."""
    parser = argparse.ArgumentParser(description="YouTube Auto Sub/Dub Studio (English only)")
    parser.add_argument("url", help="YouTube video URL")

    group = parser.add_mutually_exclusive_group()
    group.add_argument("-f", "--female", action="store_true", help="Use female voice (default)")
    group.add_argument("-m", "--male", action="store_true", help="Use male voice")

    parser.add_argument("--browser", "-b", help="Browser to extract cookies from (chrome, edge, firefox)")
    parser.add_argument("--whisper_model", "-wm", default="large-v3", help="Whisper model (tiny, base, small, medium, large-v3) (Default: large-v3)")
    parser.add_argument("--sub", "-s", action="store_true", help="Include subtitles in the output video (default: no subtitles)")

    args = parser.parse_args()

    # Force English sub & dub only
    args.lang = "en"
    args.lang_sub = "en"
    args.lang_dub = "en"
    args.mode = "both" if args.sub else "dub"

    if args.male:
        args.gender = "male"
    else:
        args.gender = "female"

    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    try:
        asyncio.run(run_pipeline(args))
    except KeyboardInterrupt:
        pass
    except Exception as e:
        console.print(f"\n[red]System Error: {e}[/red]")
