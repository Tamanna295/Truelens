from app.services.news_preprocessor import normalize_text, tokenize


def test_normalize_text_removes_urls_and_punctuation() -> None:
    raw_text = "BREAKING!!! Visit https://example.com for SECRET updates."

    assert normalize_text(raw_text) == "breaking visit for secret updates"


def test_tokenize_removes_stop_words_and_lemmatizes() -> None:
    tokens = tokenize("Doctors reported batteries were improving quickly.")

    assert "doctor" in tokens
    assert "battery" in tokens
    assert "improv" in tokens
    assert "were" not in tokens
