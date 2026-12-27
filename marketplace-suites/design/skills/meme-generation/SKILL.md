---
name: "meme-generation"
description: "Create original captioned meme images from a user-provided, rights-cleared raster image or original artwork. Use for readable visual jokes, caption layout and share-ready local image export."
license: "MIT"
compatibility: "Open Agent Skills format for Codex, Claude Code, Gemini CLI, Cursor, OpenCode, GitHub Copilot, and compatible hosts. Runtime tools are listed in Prerequisites."
metadata:
  author: "Broville"
  version: "2.0.1"
  platforms: "[\"linux\"]"
  triggers: "[\"User asks to make or generate a meme\",\"User wants a meme about a specific topic, situation, or frustration\",\"User says \\\"meme this\\\" or similar\",\"User asks for a humorous image with text overlay\",\"User wants to combine an image with caption text\"]"
  inputs: "[{\"name\":\"meme_brief\",\"description\":\"Caption/joke and permitted source image or original art direction\",\"required\":true}]"
  outputs: "[{\"name\":\"raster_image\",\"description\":\"Reviewed meme PNG/JPEG or local composition\"}]"
  tags: "[\"raster\",\"caption\",\"humor\",\"image\"]"
  related-skills: "[\"stable-diffusion-image-generation\"]"
---

# Meme Generation

## Description

Create a funny, readable raster image by pairing an original or user-supplied image with concise caption(s). Do not assume the user has licensed access to a copyrighted meme template or automatically fetch assets. This skill supplies a portable composition workflow, not a bundled image-downloader or executable template catalog.

## Prerequisites

- User's joke, topic or caption; permitted source image or explicitly requested original image generation.
- Available local image editor/rendering library or authorized image tool; no automatic dependency installs. Preserve the user's art style and output format.

## Steps

1. Identify the meme's intended audience, visual beat, caption punchline and requested image dimensions. If the user supplied art, preserve its identity; if not, use original art or a rights-cleared asset explicitly approved for use.
2. Choose composition: a single panel with caption strip, two-panel comparison, three-panel escalation or simple reaction card. Use short, understandable wording and leave enough space for the image to communicate independently.
3. Render caption with a high-contrast raster text treatment (e.g. white text with dark outline or a solid caption strip), generous margins, wrapping and a font licensed for the intended use. Do not distort/crop the subject without agreement. Use existing image tool or approved local rendering library; save to a new selected PNG/JPEG.
4. Review actual rendered image at phone and full size; fix overflow, clipping, contrast and inaccurate text. Provide alt text if useful. Do not post it to social media or send externally unless separately authorized.

## Pitfalls

- Reusing an internet meme template may need licensing; use user-provided or original materials.
- Avoid long captions that erase the joke, low contrast, inaccessible font sizes or text over the subject's expression.
- Never download unknown remote image assets or install packages automatically. Do not overwrite the source image.

## Verification

Use an original synthetic raster fixture and two captions: verify exact spelling, visible text at small width, no clipped text, preserved source dimensions or documented deliberate crop, readable exported PNG and original unchanged. For real output, inspect the final raster, not only layout code.

## Cross-References

`sprite-asset-production` for game-specific raster art, `design-taste-frontend` for visual hierarchy.
