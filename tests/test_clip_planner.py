from app.intelligence.highlight_detector import Highlight
from app.rendering.clip_planner import ClipPlanner


def test_clip_planner_respects_duration_limits():
    planner = ClipPlanner()

    highlight = Highlight(
        start=100.0,
        end=120.0,
        score=8.0,
        text="CUDA cores execute parallel calculations.",
        topic="GPU Architecture",
    )

    plans = planner.plan([highlight])

    assert len(plans) == 1

    clip = plans[0]

    assert clip.duration >= planner.min_duration
    assert clip.duration <= planner.max_duration


def test_clip_plan_has_output_name():
    planner = ClipPlanner()

    highlight = Highlight(
        start=100.0,
        end=120.0,
        score=8.0,
        text="CUDA cores execute parallel calculations.",
        topic="GPU Architecture",
    )

    plans = planner.plan([highlight])

    assert plans[0].output_name.endswith(".mp4")
