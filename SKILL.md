---
name: meeting-summary-html
disable-model-invocation: true
description: Create a grounded, self-contained HTML meeting brief from a transcript, text file, or local audio/video input. Use native audio input by default. Only use cloud transcription on explicit request.
---

# Meeting Summary HTML

This skill accepts an existing transcript or local media and produces a complete, readable, self-contained HTML meeting brief. It is designed to work as a host-neutral workflow in Pi, Codex, Claude, or another agent environment.

## Current-Host Contract

- The invoking agent processes the original sources, performs the analysis, and authors the HTML in its current session using the host's native available read, shell, and write tools. The helper does not generate the brief.
- Do not start `codex exec`, `claude`, `pi`, or any other external agent/LLM CLI; do not hard-code a text-summary model or provider, or detect environment variables to reconstruct a parent session/provider. Keep the current host's session and routing.
- The skill does not initiate delegation. Delegate only when explicitly authorized by the user's host policy, using that host's native tools and routing.
- If required host capabilities are unavailable, report the concrete blocker. Never silently switch hosts or bypass permissions. Manual invocation remains deliberate (`disable-model-invocation: true`).

## Path Resolution

Use the directory containing **this loaded SKILL.md** as `<skill-directory>`. Resolve every bundled script, reference, and example from that directory, never from the shell working directory or a hard-coded Desktop, `.codex`, or `.pi` location. Resolve user-supplied input and output paths against the invoking session's working directory before any optional directory change.

Choose the user's requested output directory; if none is supplied, use a suitable directory beside the input in the user's workspace, never an installation-directory default. Commands below show placeholders: substitute quoted absolute paths and a selected available Python interpreter (`python3` where appropriate); these are not literal runtime interpolation.

## Input Routing

1. Preserve input order. Read text, Markdown, subtitles and JSON directly, continuing through any truncated reads.
2. Consume attached audio directly in the current session. For local media use the host's native media input tool or attachment mechanism. Verify that the current host and model can actually receive the format, size and duration, including the audio track of a video. A path or a manifest alone provides no audio content.
3. Analyze the full recording directly alongside any notes. Do not generate an intermediate transcript, call STT, or require Python or a separate API key for this path. For long recordings use ordered native chunks if available, tracking offsets and avoiding duplicate claims.
4. If a source cannot be processed in full, identify the file and limitation. Request a supported attachment, shorter segments or an existing transcript. Never silently omit media or switch to external ASR.

## Optional cloud transcription

Only when the user explicitly authorizes Alibaba Cloud transcription, explain the temporary upload and run the helper with Python and the selected media paths:

~~~text
"<python-interpreter>" "<skill-directory>/scripts/prepare_meeting_input.py" --use-bailian --input "<absolute-media-path>" --output-dir "<absolute-user-output-directory>"
~~~

Repeat --input in source order. Only media is uploaded. Keep DASHSCOPE_API_KEY (or the variable selected by --api-key-env) out of logs and files. Read the complete transcript at transcript_path. Without --use-bailian, media and mixed inputs return transcript_path=null. Use source_files directly in that case.

## Generate the HTML Brief

Read [references/summary-meeting-html.md](references/summary-meeting-html.md) before drafting. It contains the full long-form HTML requirements from the original meeting-summary-html skill.

Write the final HTML in the chosen user output directory, beside the original input by default; never default to the skill installation directory. Keep the generated HTML self-contained: inline CSS, no CDN, no external font, no network request, and no required JavaScript package.

Preserve the source language unless the user requests a different output language. The HTML brief must include the required overview, chapter scan, detailed discussion, speaker summaries, viewpoint tree, and closing recap.

## Grounding and Privacy

- Process every source in full before writing the brief.
- Preserve timestamps, speaker names, uncertainty, and source language.
- Keep confirmed outcomes separate from proposals, hypotheses, risks, and open questions.
- Do not invent owners, dates, decisions, experiments, or causal claims.
- Tell the user when media was uploaded to Alibaba Cloud temporary storage for transcription.
- Revoke any API key that has ever been exposed in source code or chat history.
