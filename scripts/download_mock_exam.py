"""Download transcript for the DP-700 mock exam video."""
import os, re, requests
from youtube_transcript_api import YouTubeTranscriptApi

video_id = "CmnyV_anckg"
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out_dir = os.path.join(base_dir, "transcripts", "mock_exam")
os.makedirs(out_dir, exist_ok=True)

# Get title
resp = requests.get(
    f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json",
    timeout=10
)
title = resp.json().get("title", video_id) if resp.status_code == 200 else video_id
print(f"Title: {title}")

# Fetch transcript
ytt_api = YouTubeTranscriptApi()
transcript = ytt_api.fetch(video_id)
snippets = transcript.snippets
print(f"Snippets: {len(snippets)}")

# Format plain text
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
text = "\n\n".join(paragraphs)

# Save
safe_title = re.sub(r'[<>:"/\\|?*]', '', title).strip().replace(' ', '_')[:80]
path = os.path.join(out_dir, f"{safe_title}_plain.txt")
with open(path, "w", encoding="utf-8") as f:
    f.write(f"# {title}\n")
    f.write(f"# Video: https://www.youtube.com/watch?v={video_id}\n\n")
    f.write(text)

print(f"Saved to: {path}")
print(f"Text length: {len(text)} chars")
