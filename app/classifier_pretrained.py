import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os

MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
DEVICE = os.getenv("DEVICE", "cpu")


def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL,
        torch_dtype=torch.float32
    ).to(DEVICE)
    return {
        "tokenizer": tokenizer,
        "model": model
    }

def predict(input, tokenizer, model):
    inputs = tokenizer(
        input,
        padding=True,       # pad shorter sequences to match the longest in the batch
        truncation=True,    # cut anything longer than max_length
        max_length=512,     # model's maximum context window
        return_tensors="pt"
    ).to(DEVICE)

    # Step 3 — forward pass (numbers → logits)
    with torch.no_grad():
        outputs = model(**inputs)

    # outputs.logits = tensor([[-4.2, 4.6]])  ← raw scores per label

    # Step 4 — decode (pick highest logit → label)
    probs = torch.softmax(outputs.logits, dim=-1)
    predictions = torch.argmax(probs, dim=-1)
    
    return [
        {"label": model.config.id2label[p.item()], "score": probs[i][p].item()}
        for i, p in enumerate(predictions)
    ]