"""Czech 45b.cz audio briefings with the Gemini API: a two-host script, then two-voice text to speech.

Runs in the GitHub Action of CardanoG/45b-audio (needs the secret GEMINI_API_KEY), no login and no PC needed.
It reads the same dated briefings as the website (briefing/YYYY-MM-DD.html and briefing/makro/YYYY-MM-DD.html),
so hidden "nothing new" cards are skipped, and writes <out>/<topic>/<day>.m4a plus <out>/audio.json.

Example: python tools/generate_audio_gemini.py --day 2026-12-02 --out public
"""
import argparse
import base64
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import wave
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_audio import edition_text  # noqa: E402  (same text selection as the website)
from render_news import AUDIO_BASE, AUDIO_FEEDS, audio_file, prague_now  # noqa: E402

HOSTS = {"A": ("Jana", "Kore"), "B": ("Tomáš", "Puck")}  # speaker label -> (name, prebuilt voice)
TTS_MODELS = [m for m in (os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"), "gemini-3.8-flash-lite-tts") if m]
WORDS = {"x": 2300, "m": 3000}  # about 15 and 20 minutes of speech
CHUNK_CHARS = 2400  # one speech request
SAMPLE_RATE = 24000

SCRIPT_PROMPT = """Napiš scénář českého audiopřehledu denních zpráv webu 45b.cz jako rozhovor dvou moderátorů.
Moderátoři se jmenují {a} (label "A") a {b} (label "B").

Pravidla:
- Vycházej výhradně z textu vydání níže. Nevymýšlej žádná fakta, čísla, citace ani zdroje a nic nedoplňuj z vlastních znalostí.
- Projdi všechny karty a hlavní zprávy v pořadí vydání. Odkazy a adresy URL nečti.
- Rozlišuj potvrzené zprávy, komentáře a názory. U každého názoru nebo výhledu jmenuj autora (například „podle účtu @Jmeno“).
- Nedávej investiční rady ani doporučení, co koupit nebo prodat. {extra}
- Mluvený přirozený styl, krátké věty, střídání replik, žádná emoji ani formátování.
- Zkratky a čísla piš tak, aby se daly plynule přečíst česky.
- Na začátku se krátce představte a řekněte datum vydání, na konci stručně shrňte hlavní body.
- Rozsah zhruba {words} slov.

Výstup: pouze JSON pole objektů {{"speaker": "A" nebo "B", "text": "replika"}}, nic jiného.

TEXT VYDÁNÍ:
{text}
"""
EXTRA = {
    "x": "",
    "m": "Řekni výslovně, že cenové výhledy jsou názory uvedených autorů, ne fakta ani investiční doporučení.",
}


def log(*args):
    print(*args, flush=True)


def retry(label, func, attempts=4):
    for i in range(1, attempts + 1):
        try:
            return func()
        except Exception as exc:  # network, quota, model hiccups
            log(f"{label}: attempt {i}/{attempts} failed: {type(exc).__name__}: {str(exc)[:300]}")
            if i == attempts:
                raise
            time.sleep(10 * i)


def pick_text_models(client):
    """Plain Gemini Flash models that support generateContent, newest first (override: GEMINI_TEXT_MODEL).
    The newest one is often overloaded (503), so the caller falls back to older ones."""
    forced = os.environ.get("GEMINI_TEXT_MODEL")
    if forced:
        return [forced]
    found = []
    for model in client.models.list():
        name = (getattr(model, "name", "") or "").removeprefix("models/")
        actions = getattr(model, "supported_actions", None) or []
        if "generateContent" in actions and "flash" in name and not re.search(
                r"tts|image|live|audio|embed|lite|thinking|exp|vision|robotics|computer|-\d{2}-\d{2}", name):
            version = tuple(float(v) for v in re.findall(r"\d+(?:\.\d+)?", name)) or (0,)
            found.append((version, name))
    found.sort(reverse=True)
    names = [n for _, n in found[:5]]
    if "gemini-2.5-flash" not in names:
        names.append("gemini-2.5-flash")
    log("Text models:", names)
    return names


def write_script(client, models, feed, text, day):
    prompt = SCRIPT_PROMPT.format(a=HOSTS["A"][0], b=HOSTS["B"][0], extra=EXTRA[feed], words=WORDS[feed],
                                  text=text)

    def call(model):
        response = client.models.generate_content(
            model=model, contents=prompt,
            config={"response_mime_type": "application/json", "temperature": 0.7})
        turns = json.loads(response.text)
        turns = [{"speaker": t["speaker"] if t.get("speaker") in HOSTS else "A", "text": " ".join(str(t["text"]).split())}
                 for t in turns if isinstance(t, dict) and str(t.get("text", "")).strip()]
        if len(turns) < 8:
            raise ValueError(f"script too short ({len(turns)} turns)")
        return turns

    turns, last = None, None
    for model in models:
        try:
            turns = retry(f"{feed} script ({model})", lambda m=model: call(m), attempts=2)
            break
        except Exception as exc:
            last = exc
            log(f"{feed}: model {model} failed, trying the next one")
    if turns is None:
        raise last
    words = sum(len(t["text"].split()) for t in turns)
    log(f"{feed}: script {len(turns)} turns, {words} words")
    return turns


def chunk_turns(turns, limit=CHUNK_CHARS):
    chunks, current, size = [], [], 0
    for turn in turns:
        if current and size + len(turn["text"]) > limit:
            chunks.append(current)
            current, size = [], 0
        current.append(turn)
        size += len(turn["text"])
    if current:
        chunks.append(current)
    return chunks


def pcm_from_audio(data):
    """Raw 16-bit mono PCM from a WAV (unary response) or raw L16 (streaming) payload."""
    if data[:4] == b"RIFF":
        with wave.open(io.BytesIO(data)) as w:
            if w.getnchannels() != 1 or w.getsampwidth() != 2:
                raise ValueError(f"unexpected audio format: {w.getnchannels()} ch, {w.getsampwidth() * 8} bit")
            return w.readframes(w.getnframes())
    return data


def speak(client, turns, model):
    names = {label: HOSTS[label][0] for label in HOSTS}
    voices = [{"speaker": HOSTS[l][0], "voice": HOSTS[l][1]} for l in HOSTS]
    content = [{"type": "text", "text": t["text"],
                "annotations": [{"type": "speech_metadata", "speaker": names[t["speaker"]]}]} for t in turns]
    interaction = client.interactions.create(
        model=model,
        input=[{"type": "user_input", "content": content}],
        response_format={"type": "audio"},
        generation_config={"speech_config": {"speakers": voices}},
    )
    return pcm_from_audio(base64.b64decode(interaction.output_audio.data))


def encode_m4a(pcm, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "in.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes(pcm)
        out = Path(tmp) / "out.m4a"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "aac", "-b:a", "48k",
                        "-ac", "1", "-movflags", "+faststart", str(out)], check=True)
        out.replace(target)


def speak_with_fallback(client, feed, n, chunk):
    last = None
    for model in TTS_MODELS:
        try:
            return retry(f"{feed} speech {n} ({model})", lambda m=model: speak(client, chunk, m), attempts=3)
        except Exception as exc:
            last = exc
            log(f"{feed}: speech model {model} failed, trying the next one")
    raise last


def make_feed(client, text_models, feed, day, out):
    target = out / audio_file(feed, day)
    if target.is_file() and target.stat().st_size > 1024:
        log(f"{feed}: already available")
        return target
    turns = write_script(client, text_models, feed, edition_text(feed, day), day)
    silence = b"\x00\x00" * int(SAMPLE_RATE * 0.4)
    parts = []
    chunks = chunk_turns(turns)
    for n, chunk in enumerate(chunks, 1):
        log(f"{feed}: speech {n}/{len(chunks)} ({sum(len(t['text']) for t in chunk)} chars)")
        parts.append(speak_with_fallback(client, feed, n, chunk))
    pcm = silence.join(parts)
    minutes = len(pcm) / 2 / SAMPLE_RATE / 60
    log(f"{feed}: {minutes:.1f} min of audio")
    if minutes < 3:
        raise RuntimeError(f"{feed}: the audio is only {minutes:.1f} min long")
    encode_m4a(pcm, target)
    log(f"{feed}: saved {target} ({target.stat().st_size / 1e6:.1f} MB)")
    return target


def main():
    slug_to_feed = {slug: feed for feed, slug in AUDIO_FEEDS.items()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--day", type=date.fromisoformat, default=prague_now().date())
    parser.add_argument("--feed", choices=slug_to_feed, action="append", help="topic folder, default both")
    parser.add_argument("--out", type=Path, default=Path("public"))
    args = parser.parse_args()
    day = args.day.isoformat()
    feeds = [slug_to_feed[s] for s in dict.fromkeys(args.feed or slug_to_feed)]

    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                          http_options={"api_version": "v1beta", "timeout": 240000})
    text_models = pick_text_models(client)
    log(f"Day {day}, text models {text_models}, speech models {TTS_MODELS}")

    files = {}
    for feed in feeds:
        try:
            make_feed(client, text_models, feed, day, args.out)
            files[feed] = audio_file(feed, day)
        except Exception as exc:
            log(f"{feed}: FAILED: {type(exc).__name__}: {str(exc)[:500]}")
    if not files:
        sys.exit(1)
    manifest = {"day": day, "base": AUDIO_BASE, "files": files}
    (args.out / "audio.json").write_text(json.dumps(manifest, ensure_ascii=False) + "\n", encoding="utf-8")
    log("Done:", manifest)


if __name__ == "__main__":
    main()
