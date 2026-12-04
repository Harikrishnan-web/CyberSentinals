"""Fetch pinned CPU inference files into the ignored local runtime (Windows x64 AVX2)."""
import hashlib
import os
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile
from prepare import ROOT

BASE = ROOT/".runtime/llm"
ENGINE = "https://github.com/ggml-org/llama.cpp/releases/download/b5046/llama-b5046-bin-win-avx2-x64.zip"
WEIGHTS = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf"

def fetch(url, path, digest):
    with urlopen(url,timeout=120) as src, path.open("wb") as dest:
        shutil.copyfileobj(src,dest)
    with path.open("rb") as src:
        if hashlib.file_digest(src,"sha256").hexdigest() != digest:
            raise ValueError("Download checksum mismatch")

def main():
    BASE.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        if os.name == "nt":
            archive = Path(tmp)/"engine.zip"
            fetch(ENGINE,archive,"5d534b910f803fd5d4e137edcd58ebeb225a6b6d046ab6b3813d2c0d0ee8dcaf")
            with ZipFile(archive) as z:
                for name in z.namelist():
                    if name=="llama-cli.exe" or (Path(name).name==name and name.endswith(".dll")):
                        z.extract(name,BASE)
        weights = Path(tmp)/"qwen.gguf"
        fetch(WEIGHTS,weights,"74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db")
        weights.replace(BASE/"qwen.gguf")

if __name__=="__main__":
    main()
