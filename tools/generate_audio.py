"""Generate Czech 45b.cz audio with notebooklm-py==0.8.6.

Runs every morning in the CardanoG/45b-audio Action notebooklm-audio.yml, which signs in with the dedicated
account's master token. Locally it uses the profile in NOTEBOOKLM_HOME.
Example: python -B tools/generate_audio.py --feed cardano-midnight --day 2026-12-01
"""
import argparse
import asyncio
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from render_news import AUDIO_FEEDS, LANGS, ROOT, audio_file, has_news, parse, prague_now, read, text_of


INSTRUCTIONS = (
    "Připrav český audiopřehled denních zpráv webu 45b.cz. "
    "Vycházej výhradně z dodaného vydání a pokryj jeho hlavní zprávy. "
    "Rozlišuj potvrzené zprávy, komentáře a cenové výhledy. "
    "Nevymýšlej další fakta, citace ani čísla."
)


def edition_text(feed, day):
    t = LANGS["cs"]
    title = f"45b.cz · {t['tab'][feed]} · {day}"
    raw = read(t["feeds"][feed] + day + ".html")
    if not raw or not raw.strip():
        raise ValueError(f"{title}: briefing is missing")

    brief = parse(raw)
    if brief["issue_date"] and brief["issue_date"] != day:
        raise ValueError(f"{title}: file contains the issue date {brief['issue_date']}")
    intro = [" ".join(text_of(node).split()) for node in brief["intro"]]
    parts = [part for part in brief["parts"] if has_news(part)]
    if not any(intro) and not parts:
        raise ValueError(f"{title}: nothing to summarize")

    paragraphs = [title, brief["title"], *intro]
    if feed == "m":
        paragraphs.append(t["macro_note"])
    for part in parts:
        paragraphs.append(part["title"])
        paragraphs.extend(" ".join(text_of(node).split()) for node in part["nodes"])
    return "\n\n".join(paragraph for paragraph in paragraphs if paragraph)


def is_m4a(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open("rb") as media:
        return media.read(8)[4:] == b"ftyp"


async def generate(day, feeds, output_dir):
    from notebooklm import AudioFormat, NotebookLMClient

    editions = []
    for feed in feeds:
        target = output_dir / audio_file(feed, day)
        if is_m4a(target):
            print(f"Already available: {target}", flush=True)
            continue
        editions.append((feed, target, edition_text(feed, day)))
    if not editions:
        return

    async with NotebookLMClient.from_storage(allow_headless=True) as client:
        for feed, target, content in editions:
            title = f"45b.cz · {LANGS['cs']['tab'][feed]} · {day}"
            instructions = INSTRUCTIONS
            if feed == "m":
                instructions += " Uveď, že cenové výhledy nejsou investiční doporučení."
            print(f"Creating {title}", flush=True)
            notebook = await client.notebooks.create(title)
            source = await client.sources.add_text(notebook.id, title, content, wait=True)
            status = await client.artifacts.generate_audio(
                notebook.id,
                source_ids=[source.id],
                language="cs",
                instructions=instructions,
                audio_format=AudioFormat.DEEP_DIVE,
            )
            if not status.task_id:
                raise RuntimeError(f"{title}: audio generation returned {status.status}")
            print(f"Waiting for {title}", flush=True)
            result = await client.artifacts.wait_for_completion(notebook.id, status.task_id, timeout=1200)
            if not result.is_complete:
                raise RuntimeError(f"{title}: audio generation ended with {result.status}")

            target.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(prefix=".download-", dir=target.parent) as temp:
                downloaded = Path(temp) / target.name
                await client.artifacts.download_audio(notebook.id, str(downloaded), artifact_id=status.task_id)
                if not is_m4a(downloaded):
                    raise RuntimeError(f"{title}: the downloaded file is not M4A audio")
                downloaded.replace(target)
            print(f"Saved {target}", flush=True)
            # The notebook is no longer needed: delete it so the account's notebook limit is not exhausted.
            try:
                await client.notebooks.delete(notebook.id)
            except Exception as exc:  # cleanup must not lose a finished recording
                print(f"Could not delete notebook {notebook.id}: {exc}", flush=True)


def main():
    feed_by_slug = {slug: feed for feed, slug in AUDIO_FEEDS.items()}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--day", type=date.fromisoformat, default=prague_now().date())
    parser.add_argument("--feed", choices=feed_by_slug, action="append", required=True, help="Repeat to generate multiple topics")
    parser.add_argument("--output-dir", type=Path, default=Path(ROOT) / "audio")
    args = parser.parse_args()
    if args.day > prague_now().date():
        parser.error("--day must be today or earlier in Europe/Prague")
    feeds = [feed_by_slug[slug] for slug in dict.fromkeys(args.feed)]
    try:
        asyncio.run(generate(args.day.isoformat(), feeds, args.output_dir.resolve()))
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
