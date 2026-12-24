# GitHub Actions: automatic YouTube uploads

The repository already has a Telugu video renderer, a YouTube Data API uploader and a release-clock workflow. This guide connects the workflow to **your** YouTube channel. GitHub Actions renders the queued episode and uploads it; YouTube publishes scheduled videos at their configured times.

YouTube views cannot be guaranteed. Story selection, clear Telugu narration, audience retention and the channel's own analytics matter more than an upload workflow alone.

## 1. Prepare your GitHub repository

1. Fork or copy this repository to a repository you control. Use `main` as the default branch because the workflows check out and save progress to `main`.
2. In **Settings → Actions → General**, allow GitHub Actions and allow workflows to read and write repository contents. The workflow commits `automation_state.json` after successful uploads so it will not upload the same episode again.
3. In **Actions**, enable the `Daily Mahabharata` and `Mahabharata release clock` workflows. Scheduled workflows run from the default branch; GitHub can delay scheduled jobs, so the workflow checks YouTube's queue and uploads ahead of a release time.
4. Before connecting a different channel, initialize its upload ledger as described in [Start with your own channel](#start-with-your-own-channel). The checked-in `automation_state.json` has upload IDs from the source channel.

## 2. Create Google OAuth credentials

1. In [Google Cloud Console](https://console.cloud.google.com/), create or select a project and enable **YouTube Data API v3**.
2. Configure **Google Auth Platform** and its audience. If the OAuth app is in Testing, add the Google account that owns your YouTube channel as a test user. Google testing-mode refresh tokens can expire; use the app's production status and complete any Google verification it requires for reliable unattended uploads.
3. Create an OAuth client with application type **Desktop app** and download its JSON file as `client_secret.json` in the repository folder on your own computer. Never upload that file to GitHub.
4. Install the uploader dependencies, authenticate interactively, and save the resulting refresh-token JSON as a GitHub repository secret. Run these commands from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-youtube.txt
python automate.py --auth-only
gh auth login
gh secret set YOUTUBE_TOKEN_JSON < token.json
```

In the Google account picker, choose the account and channel you intend to publish to. If you use Windows, activate the virtual environment with `.venv\Scripts\activate` instead of the `source` command.

Add `YOUTUBE_TOKEN_JSON` under **Repository → Settings → Secrets and variables → Actions → New repository secret** if you are not using `gh`. Paste the complete contents of `token.json` as the value. Do not create a plain Actions variable for it.

`token.json` and `client_secret.json` are ignored by Git. Keep them private, do not paste them into issues or logs, and do not commit them. If a token is ever exposed, revoke it in your Google account and create a new one.

## 3. Start with your own channel

The public clone's active `shorts` and `compilations` entries refer to videos uploaded by the source channel. Keeping those entries would make this automation think your channel already has those episodes.

Before the first upload, edit the **top-level** fields in `automation_state.json`:

- Set top-level `"shorts"` to `{}`.
- Set top-level `"compilations"` to `[]`.
- Set top-level `"start_at"` to a future local India time in ISO 8601 format, for example `"2027-01-05T16:00:00+05:30"`.
- Keep the nested `original` and `english_cinematic` history unchanged. Do not remove the whole file.

Commit this change to `main`. The default schedule uses `short_interval_hours` and `shorts_per_compilation` in the same file. The examples above are just a date format; choose the launch date and time you actually want.

## 4. Preview before uploading

1. Open **Actions → Daily Mahabharata → Run workflow** on `main`.
2. Choose a story episode number from [EPISODES.md](../EPISODES.md), such as `40` for Ekalavya or `124` for Abhimanyu entering the Chakravyuha.
3. Set `dry_run` to `true`. Leave `queue_due` off. Run the workflow and inspect the logs for render errors and the generated title/description. A dry run does not contact YouTube or save upload history.

The first render installs the Telugu voice model and can take several minutes. Fix any missing voice/model or rendering errors before uploading.

## 5. Make a private test upload

Run the workflow again with the same episode, `dry_run` off, and `privacy` set to `private`. This uploads the video as private. Check the video in YouTube Studio for Telugu narration, captions, title, framing and audio before making it public. A direct manual episode upload is not the scheduled release queue.

To publish this manual test, change its visibility in YouTube Studio, or run a manual workflow selecting `public` only after you are ready for immediate publication. The workflow's manual visibility default is `private`.

## 6. Enable scheduled publishing

Once OAuth and the private test both work:

1. Confirm the top-level `start_at` is in the future and the `YOUTUBE_TOKEN_JSON` secret exists.
2. Leave the workflows enabled. `Mahabharata release clock` checks every 15 minutes. When work is due, it renders the next Telugu Short and asks YouTube to hold it privately until its scheduled public-release time.
3. The included settings publish a Short every two hours and a landscape compilation after each six distinct Shorts. From Episode 7 onward, a Short normally pairs two chapters. YouTube runs the confirmed scheduled release even if GitHub is not running at that exact minute.
4. Monitor **Actions → Mahabharata release clock** and **Actions → Daily Mahabharata** for failures. Check the corresponding video in YouTube Studio if a run reports an unconfirmed schedule; do not retry an uncertain upload until you verify whether YouTube already received it.

For a manual preview of the next due slots, run `Daily Mahabharata` with `queue_due` on and `dry_run` on. To upload an individual story immediately, leave `queue_due` off and enter its episode number.

## Recommended first stories

For strong opening tests, try the episodes below. These are story-structure recommendations, not claims about measured views:

- **23–24, Kunti and Karna:** concealed parentage and a consequential choice.
- **39–41, Arjuna and Ekalavya:** a clear skill challenge followed by an ethical conflict.
- **69–73, the dice hall:** rising stakes and Draupadi's question.
- **111–114, the Bhagavad Gita:** a personal crisis that opens into spiritual teaching.
- **124–125, Abhimanyu:** danger is clear immediately and the story has a natural cliffhanger.
- **131–138, Jayadratha and Karna:** a deadline and a climactic duel.

Start with a Telugu question or danger in the first seconds, keep the setup short, make one emotional turn, and end with a consequence or next-story tease. Review retention and swipe-away data in YouTube Studio before changing the schedule or selecting future stories.

## Common failures

- **`Missing YOUTUBE_TOKEN_JSON`:** add it as a repository Actions secret and verify that the workflow is running on the repository where you added it.
- **OAuth refresh/authentication errors:** re-authenticate locally, replace the secret with the new complete `token.json`, and check whether the Google OAuth app is still in Testing.
- **No episode is queued:** inspect top-level `shorts` in `automation_state.json`; all episodes with YouTube IDs are treated as uploaded. Confirm `start_at` and the interval settings.
- **Render or voice setup fails:** open the failed Actions run and inspect the renderer/model download logs. Keep `.engine/voice-files.json` and the corresponding verified assets in sync.
- **Duplicate/uncertain upload:** check YouTube Studio and the video ID in `automation_state.json` before retrying or editing the ledger.
