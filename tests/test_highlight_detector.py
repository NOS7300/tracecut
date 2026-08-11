from app.intelligence.highlight_detector import HighlightDetector


def test_cta_is_excluded():
    detector = HighlightDetector()

    assert detector._is_excluded(
        "This video is sponsored by Micron"
    )


def test_normal_technical_text_is_not_excluded():
    detector = HighlightDetector()

    assert not detector._is_excluded(
        "GPUs contain thousands of CUDA cores"
    )


def test_high_value_terms_score_positive():
    detector = HighlightDetector()

    score = detector._score_text(
        "CUDA cores execute parallel matrix calculations"
    )

    assert score > 0
