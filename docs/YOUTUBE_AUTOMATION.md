# GitHub Actions: Ramayanam YouTube automation

The project renders a 100-episode Telugu Ramayanam retelling with English captions, then uploads Shorts and landscape compilations through the YouTube Data API. GitHub Actions can prepare the videos and YouTube can publish them at scheduled times. No workflow can promise a particular number of views; use YouTube Analytics to learn which openings and story moments your audience responds to.

## 1. Prepare GitHub

1. Copy the repository to a GitHub account you control and use `main` as its default branch.
2. In **Settings → Actions → General**, allow Actions and grant workflows read/write access to repository contents. Successful uploads update `automation_state.json` to prevent duplicates.
3. Keep the release clock paused until you finish the OAuth setup, render preview and private upload test. The checked-in state has `automation_enabled` set to `false`.
4. The former Mahabharata scripts, dialogue, metadata and upload ledger are preserved under `archive/mahabharata/`. They are not used by the active Ramayanam pipeline.
   Ai Dev Boy

## 2. Create and protect Google OAuth credentials

1. In [Google Cloud Console](https://console.cloud.google.com/), select a project and enable **YouTube Data API v3**.
2. Configure Google Auth Platform. If the OAuth app is in Testing, add the Google account that owns the channel as a test user. Testing-mode refresh tokens can expire.
3. In **APIs & Services → Credentials**, create an **OAuth client ID → Desktop app**. Download its JSON as `client_secret.json` in the repository root on your own computer. An API key is not a replacement for OAuth.
4. Install dependencies and authenticate locally:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-youtube.txt
python automate.py --auth-only
```

Choose the channel-owning Google account. This creates `token.json`. On Windows, activate with `.venv\Scripts\activate`.

5. In GitHub, open **Repository → Settings → Secrets and variables → Actions → New repository secret**. Set the name to `YOUTUBE_TOKEN_JSON` and paste the complete contents of `token.json` as the secret value. Never put it in Actions variables, the repository, issues or logs. Alternatively, with GitHub CLI, run `gh secret set YOUTUBE_TOKEN_JSON < token.json`.

If an OAuth token or client secret has been pasted into a chat, issue, or repository, treat it as compromised: revoke it in Google Account/Cloud Console, create a fresh OAuth client, rerun authentication, and replace the GitHub secret. The local `client_secret.json` and `token.json` are ignored by Git.

## 3. Preview a Ramayanam episode

1. In **Actions → Daily Ramayanam → Run workflow**, select an episode from [EPISODES.md](../EPISODES.md).
2. Set `dry_run` to `true`, leave `queue_due` off, and run it. Review the render and metadata in the Actions logs. A dry run does not upload a video.
3. The first render may take several minutes while the Telugu voice model is installed. Resolve any rendering or voice errors before proceeding.

## 4. Test with a private upload

Run the same episode with `dry_run` off and `privacy` set to `private`. Inspect narration, English captions, title, framing and audio in YouTube Studio. The manual workflow defaults to private. Do not select `public` unless you intend to publish that episode immediately.

Manual uploads are independent of the scheduled release clock, so you can do this while `automation_enabled` is false.

## 5. Enable automatic releases when ready

After confirming the private upload and choosing a launch time:

1. Edit the top-level `automation_state.json`: set `start_at` to your chosen future India time in ISO 8601 format (for example, `2027-01-05T16:00:00+05:30`) and set `automation_enabled` to `true`. Keep `shorts` and `compilations` empty for the new channel.
2. Commit that change to `main`. The **Ramayanam release clock** checks every 15 minutes. It renders and uploads the next due video privately with YouTube's scheduled publication time.
3. The default configuration queues a Short every two hours and a landscape compilation after six Shorts. YouTube publishes confirmed scheduled uploads even if GitHub Actions is not running at the release minute.
4. Monitor **Actions → Ramayanam release clock** and **Actions → Daily Ramayanam**, and verify any uncertain upload in YouTube Studio before retrying it.

To preview the next queued slot without uploading, run **Daily Ramayanam** with `queue_due` and `dry_run` enabled.

## Common issues

- **`Missing YOUTUBE_TOKEN_JSON`:** add it as a repository Actions secret and verify it was added to the same repository running the workflow.
- **OAuth refresh/authentication errors:** authenticate again locally, replace the secret with the new complete `token.json`, and verify the OAuth app's publishing status.
- **A video was not uploaded:** inspect the Actions logs and YouTube Studio. The uploader skips episodes that already have a YouTube ID in the active state. Do not clear the upload ledger to force a retry without first checking for duplicates.
- **Render or voice setup fails:** inspect the failed Actions run and its voice/model setup logs before retrying.
