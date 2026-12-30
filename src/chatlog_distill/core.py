import hashlib
import json
import os
import re

SECRET_RE = re.compile(r"(?:\bsk-[A-Za-z0-9_-]{20,}|\bghp_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def load_transcript(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        rows = []
        for line in text.splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        data = rows
    if isinstance(data, dict):
        return data.get("messages", data.get("conversation", []))
    return data if isinstance(data, list) else []


def extract_pairs(messages, source):
    pairs = []
    last_user = None
    for index, message in enumerate(messages):
        if not isinstance(message, dict):
            continue
        role = message.get("role")
        content = str(message.get("content", "")).strip()
        if role == "user" and content:
            last_user = content
        elif role == "assistant" and content and last_user:
            pairs.append({"instruction": last_user, "output": content, "source": source, "message_index": index})
            last_user = None
    return pairs


def quality_issue(example, min_chars=20):
    text = example["instruction"] + "\n" + example["output"]
    if SECRET_RE.search(text):
        return "secret"
    if len(example["output"].strip()) < min_chars:
        return "short-output"
    if example["instruction"].strip().lower() in {"hi", "hello", "test"}:
        return "low-value-prompt"
    return None


def distill(messages_by_source, min_chars=20):
    output = []
    skipped = []
    seen = {}
    for source, messages in messages_by_source.items():
        for example in extract_pairs(messages, source):
            issue = quality_issue(example, min_chars)
            key = hashlib.sha256((example["instruction"] + "\n" + example["output"]).encode("utf-8")).hexdigest()
            if issue:
                skipped.append({"source": source, "reason": issue, "message_index": example["message_index"]})
            elif key in seen:
                skipped.append({"source": source, "reason": "duplicate", "message_index": example["message_index"]})
            else:
                seen[key] = True
                output.append(example)
    return {"examples": output, "skipped": skipped, "input_sources": len(messages_by_source)}


def iter_transcripts(root):
    if os.path.isfile(root):
        yield root
        return
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules", ".venv"}]
        for name in sorted(files):
            if name.endswith((".json", ".jsonl")):
                yield os.path.join(current, name)
