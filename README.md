# MELVOX

**Current version:** 1.1.0

<p>
  <strong>MELVOX</strong> is a premium, dark-mode audio conversion platform built on Streamlit.
  It is designed as an evolving product foundation for secure, scalable, and accessible media workflows.
</p>

> MELVOX is in active development. Version 1.1.0 provides local file and YouTube-link to MP3 conversion; the architecture is intended to grow toward broader format support, processing queues, user accounts, and a production-grade API.

---

## Overview

MELVOX converts authorized audio and video sources into MP3 while offering a polished, focused, and responsive user experience.

Current capabilities include:

- Audio/video file upload and MP3 conversion
- YouTube URL processing for permitted content
- 128, 192, 256, and 320 kbps MP3 output options
- Native FFmpeg server-side processing
- yt-dlp media discovery and download
- Browser download for converted output
- Premium dark-mode interface with MELVOX visual identity
- Responsive desktop and mobile presentation

This repository is the foundation of a larger MELVOX platform and should not be treated as a complete copyright-management or production media-processing system.

---

## Technology

| Component | Purpose |
|---|---|
| Streamlit | Application UI and session workflow |
| Python | Core application and orchestration |
| FFmpeg | Media probing and MP3 encoding |
| yt-dlp | Supported YouTube media retrieval |
| SVG assets | Logo, mark, and favicon |

---

## Repository structure

```text
.
├── app.py                  # Application entry point and conversion workflows
├── requirements.txt        # Python dependencies
├── packages.txt            # System packages for supported cloud runtimes
├── assets/
│   ├── melvox-logo.svg     # Full MELVOX logo
│   ├── melvox-mark.svg     # Standalone brand mark
│   └── favicon.svg         # Browser/favicon asset
└── README.md
```

---

## Getting started

### Prerequisites

- Python 3.10 or newer
- FFmpeg available on `PATH`
- Internet access for supported URL-based workflows
- A virtual environment is recommended

### Windows

Install FFmpeg using one of the supported package managers:

```powershell
winget install --id Gyan.FFmpeg -e
# or: scoop install ffmpeg
# or: choco install ffmpeg
```

Open a new terminal and verify the installation:

```powershell
ffmpeg -version
```

Then run MELVOX:

```powershell
cd D:\audio_tools
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

If Streamlit was started before FFmpeg was installed or `PATH` was updated, restart the terminal and Streamlit process.

### macOS

```bash
brew install ffmpeg
cd /path/to/melvox
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

### Linux

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg
cd /path/to/melvox
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the URL printed by Streamlit, usually `http://localhost:8501`.

---

## Deployment

### Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a Streamlit Community Cloud application.
3. Select the repository and set the main file to `app.py`.
4. Confirm that `requirements.txt` and `packages.txt` are detected.
5. Deploy.

The deployment package should include:

```text
app.py
requirements.txt
packages.txt
assets/
```

`requirements.txt` manages Python packages; `packages.txt` requests system-level FFmpeg where supported by the host.

### Deployment considerations

- Free tiers may sleep, restart, throttle, or have limited CPU, memory, and runtime.
- URL retrieval may be restricted or blocked by the hosting provider or source platform.
- Temporary media should be placed in ephemeral storage appropriate to the host.
- Public production deployments should add authentication, quotas, abuse controls, monitoring, and resource limits.
- Cloud behavior can differ substantially from a local Windows or Linux environment.

---

## Usage

1. Open MELVOX.
2. Select **Upload file** or **YouTube URL**.
3. Choose an MP3 bitrate.
4. Start conversion.
5. Download the resulting MP3.

Supported file types depend on FFmpeg builds and source readability. The application currently applies a 200 MB upload limit.

For URL conversion:

- Only YouTube hosts listed in the application are accepted.
- The source must be available to yt-dlp and may be subject to platform, age, region, or authentication restrictions.
- Live streams and access-controlled content may not be supported.

---

## Visual identity

MELVOX's visual assets are stored in `assets/`:

| Asset | Intended use |
|---|---|
| `assets/melvox-logo.svg` | Full wordmark and mark for navigation/headers |
| `assets/melvox-mark.svg` | Standalone symbol for compact contexts |
| `assets/favicon.svg` | Browser/tab icon |

The interface uses a premium dark palette, violet/cyan accents, responsive layout, and glass-like surfaces.

---

## Architecture and processing flow

### Uploaded media

```text
Browser upload
  -> temporary server-side source
  -> FFmpeg MP3 encoding
  -> temporary MP3
  -> Streamlit download
  -> temporary files removed
```

### Supported URL

```text
YouTube URL
  -> application validation
  -> yt-dlp metadata/media retrieval
  -> FFmpeg MP3 encoding
  -> Streamlit download
  -> temporary files removed
```

Temporary directories are cleaned after processing. This is suitable for the current application stage, not as a durable storage or distributed job-processing design.

---

## Security and responsible use

Use MELVOX only with media that you own or are authorized to download and convert.

Operators should consider:

- Copyright and platform Terms of Service
- Source and destination retention policies
- Upload and URL abuse prevention
- File-size, duration, timeout, and disk limits
- Dependency and FFmpeg security updates
- Authentication and authorization
- Secrets and environment-variable handling
- Logging without sensitive URL or media data
- Privacy disclosures and deletion controls

This project does not grant rights to copyrighted, restricted, or protected content.

---

## Known limitations

- yt-dlp behavior can change when source platforms change.
- YouTube may block a host, IP, region, account, or network.
- Free cloud runtimes may sleep or enforce strict resource limits.
- Long or concurrent conversions require a production queue and worker model.
- Temporary processing is not persistent or distributed.
- FFmpeg support varies with build and system package availability.
- Streamlit is an application framework, not a replacement for a purpose-built media API or job system.

---

## Roadmap

MELVOX is being developed as a scalable product foundation. Potential phases include:

- Additional output formats and quality profiles
- Batch and playlist workflows
- Metadata editing and artwork embedding
- Conversion history and user workspaces
- Authentication and role-based access
- Persistent object storage
- Asynchronous job queues and worker processing
- Progress and cancellation support
- REST/API service boundaries
- Usage limits and billing integration
- Observability, audit logs, and moderation controls
- Automated tests and CI/CD
- Containerized and Kubernetes deployments

Priorities may change based on security, maintainability, and user requirements.

---

## Contributing

Contributions should preserve the project's:

- Clear separation of UI, conversion, and validation responsibilities
- Defensive handling of external inputs
- Temporary-file cleanup
- Readable Streamlit code
- Accessibility and responsive behavior
- Responsible-use documentation

Before submitting changes:

1. Test local file conversion.
2. Test supported URL conversion where permitted.
3. Confirm FFmpeg and Python dependency setup.
4. Check desktop and mobile layout.
5. Document user-visible or deployment changes.

---

## License

MELVOX is licensed under the Apache License 2.0. See [LICENSE](LICENSE).

Apache-2.0 permits broad use, modification, and distribution, including in
commercial and portfolio projects, subject to the license terms. It also
provides an express patent license from contributors and terminates that patent
license under the circumstances described in the license, including patent
litigation that challenges the licensed work.

Contributors and adopters should retain applicable copyright, patent,
trademark, and attribution notices. Apache-2.0 does not transfer ownership of
the MELVOX name or trademarks and does not guarantee that every contributor's
patent or trademark rights are available for use.

---

## Project status

MELVOX is an active, evolving project. APIs, storage models, deployment
approaches, and UI structure may change as the platform matures.

