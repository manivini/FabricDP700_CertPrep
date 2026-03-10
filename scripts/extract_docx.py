"""Extract text from OneNote-exported .docx and save as readable .txt"""
from docx import Document
import os

docx_path = r"c:\VScode_Projects_local\DP700CertPrep\study_materials\Fabric Certification.docx"
txt_path = r"c:\VScode_Projects_local\DP700CertPrep\study_materials\onenote_notes.txt"

doc = Document(docx_path)

lines = []
for para in doc.paragraphs:
    text = para.text.strip()
    if text:
        # Detect headings
        if para.style and para.style.name and 'Heading' in para.style.name:
            lines.append(f"\n{'=' * 60}")
            lines.append(f"## {text}")
            lines.append('=' * 60)
        else:
            lines.append(text)

# Also extract tables if any
for table in doc.tables:
    lines.append("\n[TABLE]")
    for row in table.rows:
        cells = [cell.text.strip() for cell in row.cells]
        lines.append(" | ".join(cells))
    lines.append("[/TABLE]\n")

content = "\n".join(lines)

with open(txt_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Extracted {len(lines)} lines")
print(f"Saved to: {txt_path}")
print(f"\nFirst 30 lines preview:")
print("-" * 40)
for line in lines[:30]:
    print(line)
