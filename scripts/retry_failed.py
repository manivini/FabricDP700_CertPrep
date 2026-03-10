"""Retry downloading failed Aleksi playlist transcripts."""
import os, re, json, time, requests
from youtube_transcript_api import YouTubeTranscriptApi

BASE = r"c:\VScode_Projects_local\DP700CertPrep\transcripts\aleksi_playlist"

# Failed video IDs with their playlist sequence numbers (educational ones only)
failed = [
    (21, "Y6yUPhGPEuE", "Version Control in Microsoft Fabric"),
    (22, "D9VLkImgTO0", "Deployment Pipelines in Microsoft Fabric"),
    (23, "wnVruONnRS8", "SQL Database Project with Warehouse"),
    (24, "HsVOOuaJK7Y", "Choosing Data Stores and Tools in Microsoft Fabric"),
    (25, "-2Gnp6msG6U", "Event Triggers and Alerts with Fabric Activator"),
    (26, "0HVN53x87yg", "Microsoft Fabric Monitoring"),
]

ytt_api = YouTubeTranscriptApi()

for num, vid_id, title in failed:
    try:
        time.sleep(4)
        transcript = ytt_api.fetch(vid_id)
        snippets = transcript.snippets
        safe = re.sub(r'[<>:"/\\|?*]', '', title).replace(' ', '_')[:80]
        prefix = f"{num:02d}_"

        # Timestamped version
        ts_path = os.path.join(BASE, f"{prefix}{safe}_timestamped.txt")
        with open(ts_path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n")
            f.write(f"# Video: https://www.youtube.com/watch?v={vid_id}\n")
            f.write(f"# Snippets: {len(snippets)}\n\n")
            for s in snippets:
                m = int(s.start // 60)
                sec = int(s.start % 60)
                f.write(f"[{m:02d}:{sec:02d}] {s.text}\n")

        # Plain version
        paragraphs = []
        current = []
        last_time = 0.0
        for s in snippets:
            if s.start - last_time > 30 and current:
                paragraphs.append(" ".join(current))
                current = []
            current.append(s.text)
            last_time = s.start
        if current:
            paragraphs.append(" ".join(current))

        plain_path = os.path.join(BASE, f"{prefix}{safe}_plain.txt")
        with open(plain_path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n")
            f.write(f"# Video: https://www.youtube.com/watch?v={vid_id}\n\n")
            f.write("\n\n".join(paragraphs))

        print(f"OK #{num}: {title} ({len(snippets)} snippets)")
    except Exception as e:
        err_msg = str(e)[:120]
        print(f"FAIL #{num}: {title} - {err_msg}")
