import json
from types import SimpleNamespace as NS

from agent import run_agent
from tools import ResumeTools

RESUME = "Asha Rao\nasha@example.com\nExperience\n- Responsible for fixing bugs\nSkills\nJavaScript, SQL"
GOOD = {"summary": "ok", "scores": {"ats": 70, "impact": 40, "clarity": 60, "structure": 70},
        "fixes": ["Add results"],
        "rewrites": [{"before": "- Responsible for fixing bugs", "after": "Fixed [X] bugs"}]}


def test_java_does_not_match_javascript():
    assert ResumeTools(RESUME).match_keywords(["Java", "SQL"]) == {"present": ["SQL"], "missing": ["Java"]}


def test_invented_numbers_are_rejected():
    bad = dict(GOOD, rewrites=[{"before": "Responsible for fixing bugs", "after": "Fixed 40 bugs"}])
    assert ResumeTools(RESUME).submit_report(**bad)["accepted"] is False


def test_agent_recovers_after_rejection():
    bad = dict(GOOD, rewrites=[{"before": "made up line", "after": "x"}])
    replies = iter([bad, GOOD])

    def create(**_):
        call = NS(id="1", function=NS(name="submit_report", arguments=json.dumps(next(replies))))
        return NS(choices=[NS(message=NS(content=None, tool_calls=[call]))])

    client = NS(chat=NS(completions=NS(create=create)))
    assert run_agent(client, "fake", RESUME, on_step=lambda _: None)["overall"] == 60


def test_retries_when_model_skips_the_tool():
    call = NS(id="1", function=NS(name="submit_report", arguments=json.dumps(GOOD)))
    failures = [Exception("Tool choice is required, but model did not call a tool")]

    def create(**_):
        if failures:
            raise failures.pop()
        return NS(choices=[NS(message=NS(content=None, tool_calls=[call]))])

    client = NS(chat=NS(completions=NS(create=create)))
    assert run_agent(client, "fake", RESUME, on_step=lambda _: None)["overall"] == 60


def test_wrapped_pdf_line_is_accepted():
    resume = "Experience\n- Responsible for fixing bugs in the\ncompany website"
    rewrite = [{"before": "Responsible for fixing bugs in the company website", "after": "Fixed [X] bugs"}]
    assert ResumeTools(resume).submit_report(**dict(GOOD, rewrites=rewrite))["accepted"]


def test_bad_rewrites_are_dropped_after_one_rejection():
    tools = ResumeTools(RESUME)
    bad = dict(GOOD, rewrites=[{"before": "made up", "after": "x"}])
    results = [tools.submit_report(**bad)["accepted"] for _ in range(2)]
    assert results == [False, True] and tools.report["rewrites"] == []


def test_invented_skill_is_rejected():
    bad = dict(GOOD, rewrites=[{"before": "Responsible for fixing bugs", "after": "Fixed bugs using Docker"}])
    assert ResumeTools(RESUME).submit_report(**bad)["accepted"] is False


def test_section_is_not_sent_twice():
    tools = ResumeTools(RESUME)
    assert "text" in tools.read_section("skills")
    assert "note" in tools.read_section("skills")
