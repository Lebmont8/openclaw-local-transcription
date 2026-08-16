#!/usr/bin/env python3
"""Local audio/video transcription CLI powered by faster-whisper."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_whisper_model(
    model_name: str,
    *,
    device: str,
    compute_type: str,
    cpu_threads: int,
    local_files_only: bool,
) -> Any:
    from faster_whisper import WhisperModel

    return WhisperModel(
        model_name,
        device=device,
        compute_type=compute_type,
        local_files_only=local_files_only,
        cpu_threads=cpu_threads,
    )


def transcribe(
    media_path: Path,
    *,
    model_name: str = "small",
    device: str = "cpu",
    compute_type: str = "int8",
    cpu_threads: int = 4,
    beam_size: int = 5,
    language: str | None = None,
    local_files_only: bool = True,
) -> dict[str, Any]:
    if not media_path.is_file():
        raise FileNotFoundError(str(media_path))

    model = load_whisper_model(
        model_name,
        device=device,
        compute_type=compute_type,
        cpu_threads=cpu_threads,
        local_files_only=local_files_only,
    )
    segments, info = model.transcribe(
        str(media_path),
        beam_size=beam_size,
        vad_filter=True,
        condition_on_previous_text=True,
        language=language,
    )
    segment_list = [
        {
            "start": round(float(segment.start), 3),
            "end": round(float(segment.end), 3),
            "text": segment.text.strip(),
        }
        for segment in segments
        if segment.text.strip()
    ]
    text = " ".join(segment["text"] for segment in segment_list).strip()
    return {
        "text": text,
        "language": getattr(info, "language", language),
        "language_probability": getattr(info, "language_probability", None),
        "duration": getattr(info, "duration", None),
        "segments": segment_list,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Transcribe an audio or video file locally with faster-whisper.")
    parser.add_argument("media", type=Path)
    parser.add_argument("--model", default="small")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--cpu-threads", type=int, default=4)
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--language", default=None)
    parser.add_argument("--allow-download", action="store_true", help="Allow faster-whisper to download a missing model.")
    parser.add_argument("--json", action="store_true", help="Print timestamps and detection metadata as JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = transcribe(
            args.media,
            model_name=args.model,
            device=args.device,
            compute_type=args.compute_type,
            cpu_threads=args.cpu_threads,
            beam_size=args.beam_size,
            language=args.language,
            local_files_only=not args.allow_download,
        )
    except FileNotFoundError:
        print(f"media file not found: {args.media}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"transcription failed: {exc}", file=sys.stderr)
        return 1

    if not result["text"]:
        print("no speech detected", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
