# News on the CGS1

The installer lets you choose any of the five built-in sources and add up to eight RSS 2.0 or Atom 1.0 feeds. Give each custom feed a name, a direct HTTPS feed URL and a topic.

| Tab | Built-in sources | Refresh interval |
| --- | --- | --- |
| News | TASS, RBC, Interfax | 1 minute |
| Security | NVD, CISA KEV | 30 minutes |

**Article language.** Headlines and articles stay in the language used by the publisher. The three built-in News sources publish in Russian. For English news, deselect those sources and add your preferred English feeds to the News tab. You can keep both Security sources.

If NVD is unavailable, the service tries to fetch CVE records from CIRCL. Those records appear as **CVE · CIRCL**. Connection issues can delay updates.

## Reading and notifications

Tap a headline to read the text supplied by the feed. A **Summary** badge means the feed did not include the full article. The reader skips external images and linked web pages.

The archive builds up over time and keeps up to 48 hours of news. Each custom feed can store up to 512 KiB or 2,000 articles, whichever limit it reaches first.

The **Banners** control offers **All**, **News**, **Security** and **Off**. Both topics are enabled by default. After each restart, the first successful update of each feed runs silently. New items with publication dates can then trigger a three-second banner, at most once per minute. Tap a banner to open the article or swipe to dismiss it.

## Feed settings

The news service reads `/data/custom/cgs1-news/feeds.json` at startup. Without this file it uses all five built-in sources, as shown in the [default configuration](feeds.example.json).

The example below keeps RBC and both Security sources, then adds a feed to each tab. Replace the example URLs with actual feed URLs.

```json
{
  "defaults": ["rbc", "nvd", "cisa-kev"],
  "feeds": [
    {"name": "Science", "url": "https://example.org/science.xml", "channel": "general"},
    {"name": "Releases", "url": "https://example.org/releases.atom", "channel": "security"}
  ]
}
```

- Omit `defaults` to include all five built-in sources. Set it to `[]` to disable them. If both lists are empty the service makes no requests to publishers.
- Each custom feed needs a name of up to 40 characters and a unique URL. Omitting `channel` sends the feed to **News**. The device stores these URLs. Use public feeds without keys or passwords and keep personal configuration files out of the repository.
- Use HTTPS with a domain name that resolves to a public IPv4 address. URLs must contain at most 2,048 ASCII characters. Use Punycode for international domain names and percent encoding for non-ASCII paths. Omit explicit ports, credentials and URL fragments.
- The service follows up to two redirects on the same host. For redirects to another host, enter the final feed URL.
- Save the settings as UTF-8, up to 32 KiB. RSS and Atom responses must be uncompressed UTF-8, up to 1 MiB per response. Each poll retrieves up to 50 of the newest entries from each feed.

## Offline checks

Run these commands from this directory with Node.js. No npm installation is required.

```sh
node feed-config.js feeds.example.json
node test-feed-config.js
node test-feed-parser.js
node test-banner-all.js
node test-news-service.js
```

The first command validates the configuration format. The tests use synthetic data. The final test temporarily listens on `127.0.0.1:18767`. None of the commands contact a device or publisher.

The XML parser is [sax-js 1.4.1](vendor/sax-provenance.json). See [vendor/LICENSE.sax-js](vendor/LICENSE.sax-js) for the ISC and MIT licenses.
