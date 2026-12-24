# Ramayanam Shorts

A 100-episode Telugu narration of the Valmiki-based Ramayana, with English dialogue captions and illustrated vertical videos. Episodes cover the seven kandas through Rama's return and reign, Sita's later life, the twins Lava and Kusha, and the conclusion. This is an original, concise retelling, not a complete verse-by-verse translation. Known regional variants are identified in the episode guide.

[Browse the 100-episode guide](EPISODES.md)

## Story files

- `Ramayana.txt` contains the English caption and scene cues for each episode.
- `ramayana_te.json` contains the Telugu spoken lines. Each entry is hash-checked against the English dialogue and must have one Telugu line per scene.
- `ramayana_topics.json` contains Telugu episode titles, hooks and YouTube search metadata.
- The previous Mahabharata scripts, Telugu dialogue, episode guide, titles and upload ledger are preserved under `archive/mahabharata/`.

When editing an episode, keep scene counts aligned between `Ramayana.txt` and `ramayana_te.json`. Use lowercase character IDs from `.engine/epic.py`. Run `python -m unittest test_telugu test_publish_schedule` before publishing changes.

## Preview a render

The first render installs the Telugu voice model and can take several minutes. Install the verified renderer and voice assets before rendering:

```sh
bash .engine/setup-linux.sh
python -B daily.py --episode 1 --check
python -B daily.py --episode 1
python -B daily.py --episode 1 --landscape
```

The `--check` option validates script parsing without producing a video or uploading anything. `daily.py` never uploads.

## YouTube automation

The GitHub Actions release clock checks every 15 minutes. Its first-run automatic publishing switch is intentionally off until you configure a valid `YOUTUBE_TOKEN_JSON` secret and choose a future release time. Manual workflow uploads default to private.

After you finish credential rotation and privately review a test episode:

1. In `automation_state.json`, set `automation_enabled` to `true`.
2. Set `start_at` to your chosen future India time in ISO 8601 format, such as `2027-01-05T16:00:00+05:30`.
3. Keep the active top-level `shorts` and `compilations` empty for the new channel. Do not edit the archived upload history.
4. Commit to `main` and monitor **Actions → Ramayanam release clock**.

By default, the scheduler spaces Shorts two hours apart and creates a landscape compilation after six distinct Shorts. GitHub may delay runs; YouTube publishes confirmed scheduled uploads independently after they are queued.

See the [YouTube automation setup guide](docs/YOUTUBE_AUTOMATION.md) for Google OAuth, secret setup, private tests, and troubleshooting. Never commit or share `client_secret.json` or `token.json`.

## Sources and interpretation

This series is a modern, short-form retelling based primarily on the Valmiki Ramayana. It does not claim to include every verse, regional retelling, or interpretive tradition. The episode guide flags notable variants and summarizes the scope of each kanda.
