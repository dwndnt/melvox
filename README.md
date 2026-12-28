# MELVOX

MELVOX is a premium dark-mode Streamlit app for converting permitted media files
and YouTube links to MP3 using native FFmpeg and yt-dlp.

## Visual identity

The MELVOX logo, mark, and favicon are stored in `assets/`:

- `assets/melvox-logo.svg` — full logo used in the navigation
- `assets/melvox-mark.svg` — standalone mark
- `assets/favicon.svg` — browser/tab favicon

## Run locally

Install FFmpeg and ensure `ffmpeg` is available on `PATH`, then:

```powershell
cd D:\audio_tools
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Windows installation example (choose one):

```powershell
winget install --id Gyan.FFmpeg -e
# or
scoop install ffmpeg
# or
choco install ffmpeg
```

After installation, open a new terminal and verify:

```powershell
ffmpeg -version
```

If Streamlit was launched before FFmpeg was installed or added to PATH, close
and restart the terminal and Streamlit process. MELVOX also checks common
Windows FFmpeg locations, but PATH installation is the recommended setup.

## Streamlit Community Cloud

Set the main file to `app.py`. `requirements.txt` installs Streamlit and yt-dlp;
`packages.txt` requests FFmpeg.

Use only content you own or are authorized to download.
