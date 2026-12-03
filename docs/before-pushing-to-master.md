# Before pushing to master

**Refresh “Recently written” before your next push.** Publishing on Svbtle does not automatically update the homepage.

Run these commands from the website repository root. The refresh helper requires Python 3.9+ and has no extra dependencies.

## 1. Refresh the blog list

```sh
python3 scripts/update_recent_posts.py
```

This retrieves the Svbtle feed, selects the three latest published posts, and updates:

- `data/recent-posts.json` — the saved post snapshot
- `index.html` — the static homepage list

## 2. Review the changes

```sh
git diff -- data/recent-posts.json index.html
```

Check that there are three posts, ordered newest to oldest, with the correct publication dates, titles, and article links. If there are no newer posts, the files may have no changes.

## 3. Preview the homepage

Open `index.html` in your browser, or use your usual local static server. Find “Recently written” inside “A little corner of the internet.” Check desktop and narrow/mobile widths, open the article links, and confirm “More from my blog →” links to the blog homepage.

## 4. Run the checks

```sh
python3 -m unittest discover -s tests -v
git diff --check
```

Resolve any failures before publishing.

## 5. Include the refreshed files in your usual push

Review `git status`. If the refresh changed the snapshot or generated HTML, include **both `data/recent-posts.json` and `index.html`** in your usual commit and push to `master`.

The checked-in HTML is what visitors see. There is no automatic daily refresh or deployment-time feed fetch.

## If the feed refresh fails

The helper prints a warning, exits successfully, and leaves the saved snapshot and homepage unchanged. The previous posts remain visible. Retry the refresh later; a warning means the list was not refreshed, even though the command exited successfully.

For a manual offline update, edit the snapshot's `title`, timezone-aware ISO 8601 `published` timestamp, and absolute HTTP/HTTPS `url` fields, then render it with:

```sh
python3 scripts/update_recent_posts.py --offline
```

Repeat the review, preview, and checks above. Keep the `recent-posts:start` and `recent-posts:end` comments in `index.html`; the helper uses them to locate the generated list.

[Open the HTML checklist](before-pushing-to-master.html) · [Back to README](../README.md)
