# AssetFeed AI Detector for Flow Launcher

Checks typed or copied text with the AssetFeed AI Detector and shows the AI-written share, the verdict and the flagged paragraphs in the Flow Launcher result list.

## Use

1. Create an API key at [assetfeed.com/api-keys](https://assetfeed.com/api-keys?utm_source=flow-launcher-assetfeed&utm_medium=readme) and paste it into the plugin settings. Instead of the setting, you can set the `ASSETFEED_API_KEY` environment variable.
2. Type `ai` followed by the text, or copy some text and type `ai` alone to check the clipboard.
3. Press Enter on **Check ... for AI writing**. The result list shows the AI-written share, the verdict and the paragraphs the detector flagged as AI-written or unsure.

Nothing is sent while you type, only after you press Enter. The detector reads English text only and needs at least 50 words. The result is a probabilistic estimate, not proof. Paragraphs are the blocks of text separated by blank lines, so the clipboard is the better source for longer texts.

## Network use and privacy

- The text you check is sent to `https://api.assetfeed.com/api/v1/ai-detector/checks` when you press Enter.
- An AssetFeed API key is required. It is sent as a bearer token with each check.
- The plugin keeps the last result in one file in your temporary folder (`assetfeed-flow-last-check.json`) so it can show it after the check. The file holds the scores and the first 80 characters of each paragraph, and is replaced by the next check.
- Checks made with an API key are not stored and are not used for training, see the [inference data policy](https://assetfeed.com/inference-data-policy?utm_source=flow-launcher-assetfeed&utm_medium=readme).
- Each check uses AssetFeed credits. A text that can't be scored, such as one that is too short or not in English, is not charged. Free accounts get 100 credits a month. Pricing: [assetfeed.com/pricing](https://assetfeed.com/pricing?utm_source=flow-launcher-assetfeed&utm_medium=readme).
- To try the detector without a key, use the free check in the browser: [assetfeed.com/ai-content-detector](https://assetfeed.com/ai-content-detector?utm_source=flow-launcher-assetfeed&utm_medium=readme).
- API details: [assetfeed.com/ai-content-detector/api](https://assetfeed.com/ai-content-detector/api?utm_source=flow-launcher-assetfeed&utm_medium=readme). Privacy policy: [assetfeed.com/privacy-policy](https://assetfeed.com/privacy-policy?utm_source=flow-launcher-assetfeed&utm_medium=readme).

## Install

Once the plugin is in the store: `pm install AssetFeed AI Detector`. Until then, `pm install https://github.com/assetfeed/flow-launcher-assetfeed/releases/download/v1.0.0/Flow.Launcher.Plugin.AssetFeed.zip`.

## Develop

`pip install flowlauncher`, then `python3 -m unittest discover -s tests` runs the tests with a mocked HTTP layer.

## License

MIT. Made by [AssetFeed](https://assetfeed.com?utm_source=flow-launcher-assetfeed&utm_medium=readme).
