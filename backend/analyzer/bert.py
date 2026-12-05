"""Optional second scorer. Imported only when USE_BERT=true."""
from functools import lru_cache

MODEL_NAME = "amahdaouy/DomURLs_BERT"


@lru_cache(maxsize=1)
def _load():
    from transformers import AutoModel, AutoTokenizer

    return AutoTokenizer.from_pretrained(MODEL_NAME), AutoModel.from_pretrained(MODEL_NAME).eval()


@lru_cache(maxsize=2048)
def embed(domain):
    import torch

    tok, model = _load()
    x = tok(domain, return_tensors="pt", truncation=True)
    with torch.no_grad():
        return model(**x).last_hidden_state[:, 0]


def best_match(domain, trusted):
    import torch

    return max((torch.cosine_similarity(embed(t), embed(domain)).item(), t) for t in trusted)
