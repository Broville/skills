# Uniform grid manifest

This optional validator supports an unpadded RGBA PNG fixed grid. It intentionally rejects unsupported layouts instead of guessing. For packed atlases, trimmed sprites, opaque backgrounds, gutter/margin grids, variable frame dimensions, or indexed/transparency conventions different from RGBA, adapt validation to the actual loader. All paths are relative to this manifest.

```json
{
  "sheets": [
    {
      "id": "idle",
      "file": "Idle.png",
      "cell": [32, 32],
      "directions": ["down", "right", "up", "left"],
      "durations_ms": [120, 120, 120],
      "anchor": [16, 28],
      "allow_empty": false
    }
  ]
}
```

Each sheet has one row per listed direction/state and one column per duration. A single-direction sprite can use `["default"]`. Use positive integer pixel sizes and durations, zero-based anchor inside the frame, unique sheet IDs and directions, and a relative file path. The validator checks PNG format, RGBA, dimensions, alpha including transparent pixels, and nonempty frames unless the manifest explicitly allows them. It prints SHA-256 checksums for accepted files. Its fixture test generates a disposable four-direction, three-frame sample tests malformed variants, and verifies the order and durations of a three-frame GIF exported by an independent consumer. It does not determine artistic quality, runtime compatibility, frame-to-frame registration, or correct timing units in your engine.
