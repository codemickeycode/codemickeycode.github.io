# codemickeycode.com

The current static version of codemickeycode.com.

It uses plain HTML, CSS, and JavaScript. Open `index.html` directly for a basic preview, or serve this folder with any static file server before deployment. The shared header and footer are defined in `js/site-chrome.js`.

The landing page and additional About, Work, Notes, Life, and Contact pages are deployed from the repository root for GitHub Pages. The previous versions are preserved in `archive/`.

## Recently written

Before publishing, use the **Before pushing to master** checklist: [HTML](docs/before-pushing-to-master.html) · [Markdown](docs/before-pushing-to-master.md).

The homepage includes three published posts from [my Svbtle blog](https://blog.codemickeycode.com/) inside “A little corner of the internet.” The list is static HTML: visitors do not fetch the feed, and the feature adds no JavaScript or third-party requests.

Before pushing updates to `master`, refresh the list with Python 3.9+ (standard library only):

```sh
python3 scripts/update_recent_posts.py
```

The helper retrieves `https://blog.codemickeycode.com/feed` (Svbtle serves Atom XML), sorts by the full publication timestamps, and saves three distinct posts to `data/recent-posts.json`. It renders escaped titles and the exact article URLs into the marked region in `index.html`. Display dates use each publication timestamp's original timezone, rather than the build machine's timezone.

Review the JSON and HTML changes, then include both in your usual manual push to `master`. No scheduled workflow is configured; publishing on Svbtle alone does not refresh the homepage.

If retrieval times out, returns an error, or produces invalid/incomplete feed data, the command prints a warning, exits successfully, and leaves **both saved files unchanged**. The last successful list remains available even on a fresh checkout. Local rendering/file errors still surface as failures.

For an offline update, edit the snapshot's `title`, timezone-aware ISO 8601 `published` timestamp, and absolute HTTP/HTTPS `url` fields, then run:

```sh
python3 scripts/update_recent_posts.py --offline
```

Keep the `recent-posts:start` and `recent-posts:end` HTML comments in place; only the contents between them are generated. No build step is required to preview or deploy the checked-in site.

Run the refresh helper's checks (sorting, escaping, feed parsing, offline rendering, and failure preservation) with:

```sh
python3 -m unittest discover -s tests -v
```
