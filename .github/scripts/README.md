# Auto Rom Poster Bot

A small bot written in [Python](https://www.python.org) using [pyTelegramBotAPI](https://pypi.org/project/pyTelegramBotAPI) that posts MatrixxRevived updates to Telegram whenever a device's OTA JSON changes.

## Setup

### 1. Add secrets

In the repo, go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret | What it is |
|---|---|
| `BOT_TOKEN` | Telegram bot token from @BotFather |
| `CHAT_IDS` | Chat ID(s) of the channel/group to post releases in. Separate several with spaces |
| `PRIV_CHAT_ID` | Chat ID of the private maintainers' chat (pull request notifications) |

The bot must be added to every chat it posts in, as an admin for channels.

No GitHub token is needed: the workflow pushes with the repo's built-in `GITHUB_TOKEN`.

### 2. Configure the post

Edit the settings block at the top of `.github/scripts/post.py`:

- `CHANNEL_URL`: your release channel
- `DEFAULT_SUPPORT_URL`: support group used when a device JSON has no `support_group`
- `ANDROID_VERSION`, `BANNER_PATH`: change for new releases or banners

The banner posted with each build is `assets/banner.jpg`.

### 3. How it runs

The bot runs on GitHub Actions:

- **Automatically:** whenever a device JSON is pushed or changed, any build whose MD5 hasn't been posted before is announced, and `.github/scripts/file_ids.txt` is updated.
- **Re-post a build:** go to **Actions → Rom Poster Bot → Run workflow** and enter the build's MD5 in `repost`.

GApps builds go in the repo root as `<codename>.json`. Vanilla builds go in `vanilla/<codename>.json`.

## Credits

- [PrajjuS](https://github.com/PrajjuS): bot script
- [Ashwin DS](https://github.com/geek0609)
- [Project Matrixx](https://github.com/ProjectMatrixx): original OTA setup