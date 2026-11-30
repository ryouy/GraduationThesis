"""固定revisionでモデルを読み込み、層数・次元を実設定から取得する。"""
import re
from .validation import config

def load_model(size="0.5B", *, device=None, dtype=None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    spec=config("models")["models"][size]
    revision=spec.get("revision")
    if not revision or not re.fullmatch("[a-f0-9]{40}",revision):
        raise ValueError("固定revisionが未設定")
    device=device or ("cuda" if torch.cuda.is_available() else "cpu")
    dtype=dtype or torch.float32
    tokenizer=AutoTokenizer.from_pretrained(spec["id"],revision=revision,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(spec["id"],revision=revision,torch_dtype=dtype,trust_remote_code=False).to(device).eval()
    layers=model.config.num_hidden_layers
    hidden=model.config.hidden_size
    if spec.get("layers",layers)!=layers or spec.get("hidden_size",hidden)!=hidden:
        raise RuntimeError("モデル設定と実際の形状が不一致")
    return model,tokenizer,{"model":spec["id"],"revision":revision,"layers":layers,"hidden_size":hidden,
                            "device":device,"dtype":str(dtype),"torch":torch.__version__,
                            "gpu":torch.cuda.get_device_name(0) if device.startswith("cuda") else None}

def load_embedding(device="cpu"):
    from sentence_transformers import SentenceTransformer
    spec=config("models")["embedding"]
    return SentenceTransformer(spec["id"],revision=spec["revision"],device=device,trust_remote_code=False)

