import json

transcript_path = r"C:\Users\Piyush Kumar\.gemini\antigravity\brain\9c9f90d8-9424-4856-9afe-d83aec205285\.system_generated\logs\transcript_full.jsonl"
with open(transcript_path, "r", encoding="utf-8") as f:
    for line in f:
        if "# PHASE 4 ONLY" in line:
            obj = json.loads(line)
            with open("phase4_full_prompt.md", "w", encoding="utf-8") as out:
                out.write(obj.get("content", ""))
            print("Extracted prompt successfully, length:", len(obj.get("content", "")))
            break
