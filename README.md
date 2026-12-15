# Meeting Summary HTML

A host-neutral skill for turning a meeting transcript, text file, or local audio/video file into a grounded, self-contained HTML meeting brief. It works with Pi, Codex, Claude, or another agent with native read/write tools and, when preparation is needed, a local Python interpreter. The invoking agent processes the sources, analyzes the meeting and writes the HTML in its current session; no external agent CLI or summarization model switch is required.

![Rendered HTML meeting brief preview](docs/preview.png)

## What It Does

Read transcripts and listen to recordings directly in the current session. Mixed inputs retain their original order. Native processing needs no Python, intermediate transcript or separate ASR key. The host must be able to send the actual recording to the selected model. Support depends on the client, provider, format and recording length.

## Supported Inputs

Text-like files:

- Markdown
- Plain text
- SRT subtitles
- VTT subtitles
- JSON transcripts

Media extensions recognized by the optional helper (native support varies):

- AAC, AMR, AVI, FLAC, FLV
- M4A, MKV, MOV, MP3, MP4, MPEG
- OGG, OPUS, WAV, WEBM, WMA, WMV

## Installation and Usage (Pi)

Copy the whole skill directory, including `SKILL.md`, `scripts/`, `references/`, and `examples/`, to either:

- User scope: `~/.pi/agent/skills/meeting-summary-html`
- Project scope: `.pi/skills/meeting-summary-html`

Run `/reload` after installation or updates. Invoke explicitly:

~~~text
/skill:meeting-summary-html <input path>
/skill:meeting-summary-html <input path> — write the HTML to <output directory>
~~~

Pi does not need Codex installed. Pi uses `SKILL.md`; `agents/openai.yaml` is optional Codex UI metadata only, not an executable or a runtime model binding. Keep manual invocation (`disable-model-invocation: true`); do not enable automatic invocation or change global configuration. The skill does not initiate delegation; it is allowed only when explicitly authorized by the user's host policy through that host's native tools/routing. Missing required tools or interpreter must be reported as concrete blockers, not worked around by switching hosts or bypassing permissions.

## Workflow

Resolve bundled scripts, references, and examples from the directory containing **the loaded SKILL.md**, not the shell working directory or a hard-coded installation path. Resolve supplied input/output paths against the invoking session's working directory before any optional directory change. Choose a user output directory (beside the input if unspecified), never the skill installation directory.

Attach the recording or use a host tool that passes media to the model. If the host cannot access the recording, supply a supported attachment, shorter segments or a transcript. The skill never automatically falls back to a cloud transcription service.

Follow [references/summary-meeting-html.md](references/summary-meeting-html.md) after processing all sources. Keep the current model and host session throughout.

## Generated Brief Structure

The HTML output contains:

- Header and meeting metadata
- Full-meeting overview
- Chapter-at-a-glance
- Theme-based deep dive
- Speaker summaries
- Viewpoint tree
- Closing recap with confirmed outcomes, action items, risks, and unresolved questions

It also preserves timestamp anchors, mobile fallback, print styles, source grounding, and the distinction between confirmed and unconfirmed content.

## Authentication

Native processing follows the current provider's data policy. Only the optional Alibaba Cloud transcription path needs DASHSCOPE_API_KEY.

## Optional helper and privacy

~~~sh
python scripts/prepare_meeting_input.py --input meeting.m4a --output-dir ./out
~~~

Repeat --input to preserve source order. For media or mixed inputs the helper returns source_files and input_kinds with transcript_path set to null. The host must open the originals. Text-only runs still produce meeting-transcript.md.

Add --use-bailian only to explicitly upload media to Alibaba Cloud temporary storage for transcription. Review retention terms first. Set DASHSCOPE_API_KEY in the environment or use --api-key-env to select a variable. Never commit keys. Text files are never sent to ASR.

## Development

The deterministic helper uses Python standard-library modules and is cross-platform. Run the existing offline tests from the loaded skill directory so their `scripts` imports resolve (resolve user input/output paths before changing directories):

~~~text
cd "<skill-directory>"
"<python-interpreter>" -m unittest discover -s "<skill-directory>/tests" -v
~~~

Verification checklist: resolve bundled paths from an unrelated working directory; confirm text preparation works offline without credentials; verify native routing skips ASR and the installed/documentation copies stay synchronized. No model or ASR endpoint call is needed for these checks.

The example page can be opened directly as `index.html`, resolved from the loaded skill directory.

## Repository Layout

~~~text
.
|-- SKILL.md
|-- agents/openai.yaml
|-- scripts/
|   |-- prepare_meeting_input.py
|   `-- bailian_meeting_minutes.py
|-- references/
|   |-- summary-meeting-html.md
|   `-- transcript-summary-sketch.html
|-- examples/transcript-summary-sketch.html
|-- docs/preview.png
`-- index.html
~~~

## License

MIT.
