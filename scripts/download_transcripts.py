"""
DP-700 Cert Prep - YouTube Transcript Downloader
Downloads transcripts from Will's full course and Aleksi's playlist,
saves them as text files organized by source.

Usage: python download_transcripts.py
"""

import os
import re
import json
import requests
from youtube_transcript_api import YouTubeTranscriptApi

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRANSCRIPTS_DIR = os.path.join(BASE_DIR, "transcripts")

# ── Will's Full Course (single video) ──────────────────────────────────────
WILL_VIDEO_ID = "KiB4eAeFRsw"
WILL_DIR = os.path.join(TRANSCRIPTS_DIR, "will_course")

# ── Aleksi's Playlist ──────────────────────────────────────────────────────
ALEKSI_PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLlqsZd11LpUEaz9mgMR-mQgbvscTI0Q5x"
ALEKSI_DIR = os.path.join(TRANSCRIPTS_DIR, "aleksi_playlist")


def get_playlist_video_ids(playlist_url):
    """Extract video IDs from a YouTube playlist page."""
    resp = requests.get(playlist_url)
    video_ids = re.findall(r'watch\?v=([a-zA-Z0-9_-]{11})', resp.text)
    return list(dict.fromkeys(video_ids))  # deduplicate, preserve order


def get_video_title(video_id):
    """Try to get video title from YouTube oembed API."""
    try:
        resp = requests.get(
            f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json",
            timeout=10
        )
        if resp.status_code == 200:
            return resp.json().get("title", video_id)
    except Exception:
        pass
    return video_id


def sanitize_filename(name, max_len=80):
    """Make a string safe for use as a filename."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip().replace(' ', '_')
    return name[:max_len]


def format_transcript(transcript_snippets):
    """Convert transcript snippets to readable text with timestamps."""
    lines = []
    for s in transcript_snippets:
        mins = int(s.start // 60)
        secs = int(s.start % 60)
        lines.append(f"[{mins:02d}:{secs:02d}] {s.text}")
    return "\n".join(lines)


def format_transcript_plain(transcript_snippets):
    """Convert transcript snippets to plain text (no timestamps) for easy reading."""
    # Group into paragraphs roughly every 30 seconds
    paragraphs = []
    current = []
    last_time = 0.0
    for s in transcript_snippets:
        if s.start - last_time > 30 and current:
            paragraphs.append(" ".join(current))
            current = []
        current.append(s.text)
        last_time = s.start
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs)


def download_single_video(video_id, output_dir, prefix=""):
    """Download transcript for a single video, save timestamped + plain versions."""
    os.makedirs(output_dir, exist_ok=True)
    title = get_video_title(video_id)
    safe_title = sanitize_filename(title)
    filename_base = f"{prefix}{safe_title}" if prefix else safe_title

    ytt_api = YouTubeTranscriptApi()

    try:
        transcript = ytt_api.fetch(video_id)
        snippets = transcript.snippets

        # Save timestamped version
        ts_path = os.path.join(output_dir, f"{filename_base}_timestamped.txt")
        with open(ts_path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n")
            f.write(f"# Video: https://www.youtube.com/watch?v={video_id}\n")
            f.write(f"# Snippets: {len(snippets)}\n")
            duration_min = snippets[-1].start / 60 if snippets else 0
            f.write(f"# Duration: ~{duration_min:.0f} minutes\n\n")
            f.write(format_transcript(snippets))

        # Save plain reading version
        plain_path = os.path.join(output_dir, f"{filename_base}_plain.txt")
        with open(plain_path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n")
            f.write(f"# Video: https://www.youtube.com/watch?v={video_id}\n\n")
            f.write(format_transcript_plain(snippets))

        print(f"  ✓ {title} ({len(snippets)} snippets, ~{duration_min:.0f} min)")
        return {"id": video_id, "title": title, "snippets": len(snippets), "duration_min": round(duration_min)}

    except Exception as e:
        print(f"  ✗ {title} - Error: {e}")
        return {"id": video_id, "title": title, "error": str(e)}


def main():
    print("=" * 70)
    print("DP-700 Transcript Downloader")
    print("=" * 70)

    # ── Will's Course ──
    print(f"\n📹 Downloading Will's full course transcript...")
    will_result = download_single_video(WILL_VIDEO_ID, WILL_DIR)

    # Save metadata
    with open(os.path.join(WILL_DIR, "_metadata.json"), "w", encoding="utf-8") as f:
        json.dump({"source": "Will's DP-700 Full Course", "video_id": WILL_VIDEO_ID, "result": will_result}, f, indent=2)

    # ── Aleksi's Playlist ──
    print(f"\n📹 Downloading Aleksi's playlist transcripts...")
    video_ids = get_playlist_video_ids(ALEKSI_PLAYLIST_URL)
    print(f"   Found {len(video_ids)} videos in playlist\n")

    aleksi_results = []
    for i, vid_id in enumerate(video_ids, 1):
        prefix = f"{i:02d}_"
        result = download_single_video(vid_id, ALEKSI_DIR, prefix=prefix)
        aleksi_results.append(result)

    # Save metadata
    with open(os.path.join(ALEKSI_DIR, "_metadata.json"), "w", encoding="utf-8") as f:
        json.dump({"source": "Aleksi's DP-700 Playlist", "playlist_url": ALEKSI_PLAYLIST_URL, "results": aleksi_results}, f, indent=2)

    # ── Summary ──
    success_count = sum(1 for r in aleksi_results if "error" not in r)
    print(f"\n{'=' * 70}")
    print(f"DONE!")
    print(f"  Will's course: {'✓' if 'error' not in will_result else '✗'}")
    print(f"  Aleksi's playlist: {success_count}/{len(aleksi_results)} videos")
    print(f"\nTranscripts saved to: {TRANSCRIPTS_DIR}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
