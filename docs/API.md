# API Reference

Base server: local port `8090` (`dashboard.py`, `ThreadingHTTPServer`).  
All JSON responses use `Content-Type: application/json; charset=utf-8`.

---

## `GET /`
Serves the single-page PC and phone web dashboard (`text/html`).

- **Success:** `200 OK`

---

## `GET /api/network`
Returns detected active local IPv4 addresses and ready-to-use phone URLs.

- **Success:** `200 OK`
```json
{
  "port": 8090,
  "urls": [
    {
      "name": "Wi-Fi",
      "ip": "<local-ipv4>",
      "url": "<scheme-and-host>",
      "primary": true
    }
  ]
}
```

---

## `GET /api/images`
Lists generated image files in `Output/` (`.png`, `.jpg`, `.jpeg`, `.webp`), sorted newest first.

- **Success:** `200 OK`
```json
{
  "files": ["mountain.png", "sunset.png"]
}
```

---

## `GET /api/image?file=<filename>`
Serves a specific image from `Output/`.

- **Query Parameter:** `file` — basename of the image file (directory paths are stripped).
- **Success:** `200 OK` (`image/png`)
- **Error:** `404 Not Found` if file does not exist or resolves outside `Output/`.

---

## `POST /api/generate`
Runs `engine/generate_image.py` synchronously for the request and saves `Output/<name>.png`.

- **Request Body:**
```json
{
  "prompt": "a quiet mountain lake at sunrise",
  "format": "9:16",
  "steps": 8,
  "name": "lake"
}
```
  - `prompt` (string, required): exact raw prompt.
  - `format` (string, optional): `"9:16"` (default), `"16:9"`, or `"1:1"`.
  - `steps` (integer, optional): clamped to `4`–`20` (default `8`).
  - `name` (string, required): sanitized to letters, numbers, `-`, and `_`.

- **Success:** `200 OK`
```json
{
  "ok": true,
  "filename": "lake.png",
  "path": "C:\\Image_Studio\\Output\\lake.png",
  "elapsed": 45.2
}
```
- **Canceled:** `200 OK`
```json
{
  "ok": false,
  "canceled": true
}
```
- **Validation Error:** `400 Bad Request` (`File name is required`, `Invalid file name`, or `Empty prompt`).
- **Generation Error:** `500 Internal Server Error` (`{ok: false, error: "..."}`).

---

## `POST /api/cancel`
Terminates the currently active generation process tree (`taskkill /F /T /PID`).

- **Success:** `200 OK`
```json
{
  "ok": true,
  "canceled": true
}
```
