
from functools import cache


MODEL_NAME = 'cointegrated/rubert-tiny-toxicity'


@cache
def load_model():
    import torch
    from transformers import (
        AutoModelForSequenceClassification,
        AutoTokenizer,
    )

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
    )
    model.eval()
    return tokenizer, model


def get_toxicity_score(text: str) -> float:
    """Вернуть оценку токсичности от 0 до 1."""
    import torch

    tokenizer, model = load_model()

    inputs = tokenizer(
        text,
        return_tensors='pt',
        truncation=True,
        padding=True,
    )

    with torch.inference_mode():
        logits = model(**inputs).logits
        probabilities = torch.sigmoid(logits)[0]

        score = (
            1
            - probabilities[0] * (1 - probabilities[-1])
        )

    return score.item()


def is_toxic(text: str) -> bool:
    """Определить, достигла ли оценка заданного порога."""
    from core.constants import TOXICITY_THRESHOLD

    return get_toxicity_score(text) >= TOXICITY_THRESHOLD
