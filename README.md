# Scholar Pal

Turn a research paper into a searchable study guide and a chaptered audio lecture with your own coding agent. Open the resulting HTML file directly in your browser. The reader needs no server, account or CDN.

[![Scholar Pal animated feature tour: the Transformer study guide, math lab, research lineage, audiobook and Pages publishing](media/overview.gif)](media/scholar-pal.mp4)

[Watch the 28-second launch film](https://raw.githubusercontent.com/AliRezaei-Code/scholar-pal/main/media/scholar-pal.mp4) · [Fork Scholar Pal](https://github.com/AliRezaei-Code/scholar-pal/fork) · [Read the original paper](https://arxiv.org/abs/1706.03762)

## Put a paper on your own GitHub Pages site

The repository includes a ready-to-publish dashboard for **Attention Is All You Need** by Vaswani et al. (2017). Explore scaled dot-product attention, listen to 18 short chapters, or follow the research timeline back to earlier translation systems. Page links open the original PDF. The example is an independent teaching guide.

1. **Fork** this repository into your account. Keep the default branch.
2. In **your fork**, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, select **main** and **/docs**, then **Save**.
4. After GitHub finishes deploying, use the link in Pages settings. With the original repository name, the usual URL is `https://YOUR-USERNAME.github.io/scholar-pal/`.

The example works without Python, an agent, API keys or a custom workflow. You can also open [docs/index.html](docs/index.html) locally after cloning. See [GitHub’s Pages instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) for permissions and availability.

### Replace the example with your own dashboard

Clone **your fork**, install the CLI as shown below and generate a study. From your repository root, run

```sh
scholar-pal run paper.pdf studies/mine --agent codex
scholar-pal pages studies/mine
# Open docs/index.html and review every public section before committing.
git add docs/index.html docs/.nojekyll
git commit -m "Publish my paper guide"
git push origin main
```

Pages automatically redeploys after the push. To make citations clickable, add `--pdf https://arxiv.org/pdf/1706.03762` to the export command, substituting the correct public PDF. Without a URL, citations show the page number. Use `--site docs/another-paper` to publish a second guide at a separate path. Running `scholar-pal pages` without a study restores the Transformer example at the root.

**Publication warning** — The export replaces the destination index.html. It omits raw extracted pages, agent logs and unknown fields, but publishes the guide, transcript, links and any quotations they contain. Review the content and avoid private URLs. GitHub serves everything under docs/. Keep private studies outside that folder and out of Git. Never copy the local study HTML into docs/.

## Try the two-minute demo

Requires Python 3.10+. From the cloned repository, in a virtual environment, run

```sh
python -m pip install .
scholar-pal demo studies/demo
```

Open **studies/demo/index.html**. Search for “residual”, expand the worked derivation in Math lab, then click a page number to check the original text. Press play to hear the two sample chapters. The demo is a short teaching example and makes no model calls.

## Study a paper

Install Poppler for PDF extraction (on Ubuntu, `sudo apt install poppler-utils`). Install and sign into your preferred agent separately. Pick a fresh output directory for each study.

```sh
scholar-pal run arxiv:1706.03762 studies/attention --agent codex \
  --focus "Explain tensor shapes and derive the attention scaling factor"
scholar-pal run paper.pdf studies/paper --agent opencode
```

Local UTF-8 text and Markdown work without Poppler. Form feeds delimit pages. The arXiv downloader accepts modern numeric IDs with optional version suffixes. For scans, run OCR first. Check extraction quality, especially tables, equations and multi-column pages.

| Agent | --agent | Command prefix |
|---|---|---|
| Codex | codex | codex exec --skip-git-repo-check |
| Claude Code | claude | claude -p |
| OpenCode | opencode | opencode run |
| Pi | pi | pi -p |
| Oh My Pi | omp | omp -p |
| Antigravity | antigravity | agy -p |

These are command presets. Versions, permissions and model output limits vary. To add another agent, use `--command 'my-agent --print'`. Scholar Pal appends a single prompt argument and launches the executable without a shell inside the study directory. The agent must read files there and return a JSON object on standard output. Put logs on standard error. The timeout is one hour.

## Use an existing agent session

For long papers and full-length lectures, use this workflow so your agent can write the guide incrementally. Give your agent [the reusable skill](skills/scholar-pal/SKILL.md) or ask it to follow these steps.

1. Run `scholar-pal prepare paper.pdf studies/my-paper`.
2. Read the generated brief.md, example.json and source.txt in studies/my-paper. Write guide.json there following the brief.
3. Run `scholar-pal build studies/my-paper`. Edit guide.json and rebuild as needed.

If automatic generation returns invalid JSON, check response.txt in the study folder. Ask the agent to repair it into guide.json and run build. You can customize the [teaching instructions](scholarpal/brief.md) and use the [example](scholarpal/example.json) as the data contract. All sections are required. Math and lineage may be empty lists. Page numbers start at one and correspond to extracted pages.

## What you get

- **Overview** with the central finding, methods, evidence and caveats.
- **Foundations and glossary** for prerequisites, terminology and notation.
- **Math lab** with Unicode formulas, symbol definitions, stepwise derivations and numerical examples.
- **Research lineage** with a chronological account of related work, its relevance, source pages and optional primary links.
- **Audiobook** with spoken explanations independent of visual material. The brief targets 18 chapters where appropriate. Browser playback uses the default speech engine. Changing speed or resuming restarts the current short passage. Voice availability and network use depend on your browser.
- **lecture.txt** for other TTS tools. For local WAV export install eSpeak NG and run `scholar-pal build studies/my-paper --wav`.

## Privacy and accuracy

The private study HTML embeds the full extracted paper. Only share it when you have permission. Generated files under studies/ are ignored by Git. Your chosen agent may transmit text to its provider, use tools and incur charges. Use a restricted, read-only agent environment for untrusted documents. The study directory alone is not a sandbox. Review agent permissions before running.

Validation checks field types, page bounds and HTTPS link format. It cannot verify that a page supports a claim, a derivation is valid or a cited work influenced the authors. Check against the original and review the lecture before relying on it.

## Development

Run `python -m unittest discover -s tests` and `python -m scholarpal demo studies/local-demo`. The Python runtime uses only the standard library. To regenerate the silent, editorial motion graphics, install Pillow and FFmpeg and run `python tools/render_media.py`. See [DESIGN.md](DESIGN.md) for the reader and media design system. Contributions to the agent presets, teaching brief and reader are welcome.

[MIT license](LICENSE)
