"""Tools the agent can call. Each does a check that plain Python does reliably."""
import os
import re

from matching import exact_match, similarity
from parser import split_sections

WEAK_STARTS = ("responsible for", "worked on", "helped", "involved in", "assisted", "duties included")
BULLET = re.compile(r"^[-•*▪●]\s*")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
SCORES = ("ats", "impact", "clarity", "structure")
WATCH_SKILLS = ["Docker", "Kubernetes", "AWS", "Azure", "TensorFlow", "PyTorch", "Java"]


def normalise(line: str) -> str:
    return " ".join(BULLET.sub("", line.strip()).lower().split())


class ResumeTools:
    def __init__(self, resume: str, job: str = ""):
        self.resume = resume
        self.job = job
        self.sections = split_sections(resume)
        self.report = None
        self.rejections = 0
        self.already_read = set()
        self.keyword_result = {"present": [], "missing": []}

    def read_section(self, name: str):
        if name not in self.sections:
            return {"error": f"No section '{name}'", "available": list(self.sections)}
        if name in self.already_read:
            return {"note": "You already read this section. Call submit_report now."}
        self.already_read.add(name)
        return {"text": self.sections[name][:2000]}

    def check_basics(self):
        lines = [normalise(l) for l in self.resume.splitlines() if l.strip()]
        return {
            "has_email": bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", self.resume)),
            "has_phone": bool(re.search(r"\+?\d[\d\s-]{8,}\d", self.resume)),
            "has_link": bool(re.search(r"linkedin\.com|github\.com", self.resume, re.I)),
            "word_count": len(self.resume.split()),
            "sections_found": list(self.sections),
            "weak_lines": [l for l in lines if l.startswith(WEAK_STARTS)][:8],
        }

    def match_keywords(self, keywords: list):
        """The model picks keywords from the job ad; Python checks which are really there."""
        present, missing = [], []
        for word in keywords[:25]:
            found = exact_match(self.resume, word)
            # Semantic matching is opt-in: turn it on once your evaluation shows it helps.
            if not found and os.getenv("MATCHER") == "hybrid":
                found = similarity(self.resume, word) >= float(os.getenv("THRESHOLD", "0.6"))
            (present if found else missing).append(word)
        self.keyword_result = {"present": present, "missing": missing}
        return self.keyword_result

    def submit_report(self, summary: str, scores: dict, fixes: list, rewrites: list):
        """Guardrail: reject bad reports so the agent has to correct itself."""
        problems = []
        for key in SCORES:
            value = scores.get(key)
            if not isinstance(value, (int, float)) or not 0 <= value <= 100:
                problems.append(f"scores.{key} must be a number from 0 to 100")
        if not all(isinstance(f, str) for f in fixes):
            problems.append("fixes must be a list of strings")
        # PDFs wrap one sentence over several lines, so search the whole text.
        text = " ".join(normalise(l) for l in self.resume.splitlines() if l.strip())
        good, bad = [], []
        for item in rewrites:
            before, after = item.get("before", ""), item.get("after", "")
            invented = set(NUMBER.findall(after)) - set(NUMBER.findall(before))
            if not before or normalise(before) not in text:
                bad.append(f"'before' is not text from the resume: {before[:80]!r}")
            elif invented:
                bad.append(f"Invented numbers {sorted(invented)}; use [X] instead")
            elif any(exact_match(after, s) and not exact_match(self.resume, s) for s in WATCH_SKILLS):
                bad.append("Added a skill that is not in the resume; remove it")
            else:
                good.append(item)
        # After one retry, drop bad rewrites instead of looping. They are never shown.
        if self.rejections < 1:
            problems += bad
        if problems:
            self.rejections += 1
            return {"accepted": False, "problems": problems,
                    "next_step": "Do not read sections again. Fix these and call submit_report."}
        self.report = {
            "summary": summary,
            "scores": scores,
            "overall": round(sum(scores[k] for k in SCORES) / len(SCORES)),
            "fixes": fixes,
            "rewrites": good,
            "keywords": self.keyword_result,
        }
        return {"accepted": True}


def _tool(name, description, properties):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties, "required": list(properties)},
    }}


STRING = {"type": "string"}
STRINGS = {"type": "array", "items": STRING}

SCHEMAS = [
    _tool("read_section", "Read one resume section.", {"name": STRING}),
    _tool("check_basics", "Contact details, length, sections found and weak lines.", {}),
    _tool("match_keywords", "Check which job-ad keywords appear in the resume.", {"keywords": STRINGS}),
    _tool("submit_report", "Finish by submitting the final review.", {
        "summary": STRING,
        "scores": {"type": "object", "properties": {k: {"type": "number"} for k in SCORES},
                   "required": list(SCORES)},
        "fixes": STRINGS,
        "rewrites": {"type": "array", "items": {
            "type": "object", "properties": {"before": STRING, "after": STRING},
            "required": ["before", "after"]}},
    }),
]
