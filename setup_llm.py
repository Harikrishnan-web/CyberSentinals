"""Install the pinned local inference engine and model using only Python's standard library."""
import hashlib
import http.client
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from prepare import ROOT

BASE = Path(os.environ.get("CYBERSENTINEL_LLM_DIR") or ROOT / ".runtime/llm").expanduser().resolve()
WEIGHTS = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf"
MODEL_HASH = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
MODEL_BYTES = 491400032
RELEASE = "https://github.com/ggml-org/llama.cpp/releases/download/b5046"
ARCHIVES = {
    "win-avx2-x64": "5d534b910f803fd5d4e137edcd58ebeb225a6b6d046ab6b3813d2c0d0ee8dcaf",
    "macos-arm64": "2aeed11c27e005722fa2247163f696092f8a0be7a9adfde18f259e68a80d7990",
    "macos-x64": "49ccbdfdc1c03371ba669753e43a4a1fd4f9b1606b502d724f36b5587777ee68",
    "ubuntu-arm64": "dfa3734477962ff88f1abbc5b08c7e3f63fdd5ed7bdf13ce8a8d6720316ebc13",
    "ubuntu-x64": "10195e6ccc8ef5908e6d5842f9ca34389a22338b0d6ab618cfa0f909b461a28e",
}
CLI = "llama-cli.exe" if os.name == "nt" else "llama-cli"


def archive_tag():
    system = {"Windows": "win-avx2", "Darwin": "macos", "Linux": "ubuntu"}.get(platform.system())
    arch = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(platform.machine().lower())
    return f"{system}-{arch}"


def engine_path():
    for path in (BASE / archive_tag() / CLI, BASE / CLI):
        if path.is_file():
            return path
    found = shutil.which(CLI)
    return Path(found) if found else None


def engine_env(engine):
    env = os.environ.copy()
    if sys.platform.startswith("linux"):
        env["LD_LIBRARY_PATH"] = str(engine.parent) + (os.pathsep + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    return env


def works(engine):
    if not engine:
        return False
    try:
        result = subprocess.run([str(engine), "--version"], env=engine_env(engine), capture_output=True, timeout=15)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(url, target, digest, size=None):
    if target.is_file() and sha(target) == digest:
        return
    part = target.with_suffix(target.suffix + ".part")
    for attempt in range(3):
        offset = part.stat().st_size if part.exists() else 0
        if offset and (size is None or offset >= size):
            if sha(part) == digest:
                part.replace(target)
                return
            if size is not None:
                part.unlink()
                offset = 0
        try:
            print(f"{target.name}: downloading from {offset:,} bytes (attempt {attempt+1}/3)", flush=True)
            headers = {"Accept-Encoding": "identity", "User-Agent": "CyberSentinel-Setup/1"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            with urlopen(Request(url, headers=headers), timeout=45) as response:
                append = response.status == 206
                if append and not re.match(rf"^bytes {offset}-", response.headers.get("Content-Range", "")):
                    raise ValueError("Unexpected download range")
                with part.open("ab" if append else "wb") as dest:
                    last = time.monotonic()
                    while chunk := response.read(256 * 1024):
                        dest.write(chunk)
                        if time.monotonic() - last >= 3:
                            print(f"  {dest.tell()/1048576:.1f} MiB received", flush=True)
                            last = time.monotonic()
            if size and part.stat().st_size < size:
                raise ConnectionError("Transfer ended early")
            if sha(part) != digest:
                part.unlink()
                raise ValueError("Downloaded file failed SHA-256 verification")
            part.replace(target)
            return
        except HTTPError as exc:
            if exc.code == 416 and part.exists():
                part.unlink()
            elif exc.code < 500 and exc.code not in (408, 429):
                raise
            error = exc
        except PermissionError:
            raise
        except (URLError, TimeoutError, ConnectionError, http.client.HTTPException, ValueError) as exc:
            error = exc
        print(f"  {error}", flush=True)
        if attempt < 2:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not finish {target.name}: {error}. Run setup again to resume.")


def install_engine():
    if works(engine_path()):
        return
    tag = archive_tag()
    if tag not in ARCHIVES:
        raise RuntimeError(f"No bundled engine for {platform.system()} {platform.machine()}. Install a compatible llama-cli b5046 on PATH.")
    archive = BASE / (tag + ".zip")
    fetch(f"{RELEASE}/llama-b5046-bin-{tag}.zip", archive, ARCHIVES[tag])
    destination = BASE if os.name == "nt" else BASE / tag
    destination.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BASE) as tmp, ZipFile(archive) as zipped:
        stage = Path(tmp)
        for entry in zipped.infolist():
            name = Path(entry.filename).name
            if name == CLI or name.endswith((".dll", ".so", ".dylib", ".metal")):
                with zipped.open(entry) as src, (stage / name).open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        (stage / CLI).chmod(0o755)
        for path in sorted(stage.iterdir(), key=lambda p: p.name == CLI):
            path.replace(destination / path.name)
    if not works(destination / CLI):
        raise RuntimeError(f"The {tag} engine could not start. Check OS libraries and CPU support; the Windows build requires AVX2.")
    archive.unlink()


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    with (BASE / "setup.lock").open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Another setup is running. Wait for that terminal to finish.") from exc
        install_engine()
        fetch(WEIGHTS, BASE / "qwen.gguf", MODEL_HASH, MODEL_BYTES)
        print("Local AI ready. Model checksum verified.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except PermissionError as exc:
        sys.exit(f"Local AI setup needs write access: {exc}. Set CYBERSENTINEL_LLM_DIR to a writable folder and relaunch.")
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(f"Local AI setup failed: {exc}")

