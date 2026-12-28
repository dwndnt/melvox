import re
import shutil
import subprocess
import tempfile
import base64
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st
import yt_dlp


MAX_UPLOAD_BYTES = 200 * 1024 * 1024
QUALITIES = [128, 192, 256, 320]
APP_VERSION = "1.1.0"
YOUTUBE_HOSTS = {
    "youtube.com", "www.youtube.com", "m.youtube.com",
    "music.youtube.com", "youtu.be", "www.youtu.be",
}


def safe_name(value, fallback="melvox"):
    name = re.sub(r"[^\w.-]+", "-", value or "", flags=re.UNICODE).strip(".-_")
    name = re.sub(r"-+", "-", name)
    return name[:100] or fallback


def run_ffmpeg(source, output, quality):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        common_paths = [
            Path("C:/ffmpeg/bin/ffmpeg.exe"),
            Path("C:/Program Files/ffmpeg/bin/ffmpeg.exe"),
            Path.home() / "scoop" / "shims" / "ffmpeg.exe",
            Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Links" / "ffmpeg.exe",
        ]
        ffmpeg = next((str(path) for path in common_paths if path.is_file()), None)
    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg executable was not found. Install FFmpeg and restart the "
            "terminal/Streamlit process, or add ffmpeg to PATH."
        )

    command = [
        ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(source), "-vn", "-codec:a", "libmp3lame",
        "-b:a", f"{quality}k", "-map_metadata", "-1", str(output),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    except FileNotFoundError as exc:
        raise RuntimeError(
            "FFmpeg was found during setup but could not be started. "
            "Verify the executable and restart Streamlit."
        ) from exc
    if result.returncode != 0:
        detail = (result.stderr or "FFmpeg could not convert this media file.")[-1200:]
        raise RuntimeError(detail)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FFmpeg did not produce an MP3 file.")


def convert_upload(uploaded_file, quality):
    suffix = Path(uploaded_file.name).suffix or ".media"
    with tempfile.TemporaryDirectory(prefix="melvox-upload-") as temp_dir:
        source = Path(temp_dir) / f"input{suffix.lower()}"
        output = Path(temp_dir) / "output.mp3"
        source.write_bytes(uploaded_file.getbuffer())
        run_ffmpeg(source, output, quality)
        data = output.read_bytes()
    base_name = safe_name(Path(uploaded_file.name).stem)
    return data, f"{base_name}.mp3"


def validate_youtube_url(value):
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Please enter a valid http or https URL.")
    if (parsed.hostname or "").lower() not in YOUTUBE_HOSTS:
        raise ValueError("Only youtube.com and youtu.be URLs are supported.")


def convert_youtube(url, quality):
    validate_youtube_url(url)
    with tempfile.TemporaryDirectory(prefix="melvox-url-") as temp_dir:
        folder = Path(temp_dir)
        source = folder / "download.%(ext)s"
        output = folder / "output.mp3"
        base_options = {
            "format": "bestaudio/best",
            "outtmpl": str(source),
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "retries": 5,
            "fragment_retries": 5,
            "extractor_retries": 3,
            "file_access_retries": 3,
            "socket_timeout": 30,
            "sleep_requests": 1,
            "http_headers": {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
            },
        }
        try:
            with yt_dlp.YoutubeDL(base_options) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title") or "YouTube audio"
        except yt_dlp.utils.DownloadError as exc:
            message = str(exc)
            transport_reset = (
                "ConnectionResetError" in message
                or "forcibly closed" in message
                or "Unable to download API page" in message
                or "TransportError" in message
            )
            if transport_reset:
                ipv4_options = dict(base_options)
                ipv4_options["source_address"] = "0.0.0.0"
                try:
                    with yt_dlp.YoutubeDL(ipv4_options) as ydl:
                        info = ydl.extract_info(url, download=True)
                        title = info.get("title") or "YouTube audio"
                except yt_dlp.utils.DownloadError as retry_exc:
                    raise RuntimeError(
                        "YouTube could not be reached because the network connection "
                        "was reset. Check the internet/VPN/proxy/firewall, update "
                        "yt-dlp, then retry. YouTube or the network may also be blocking "
                        f"this environment. ({retry_exc})"
                    ) from retry_exc
            else:
                raise RuntimeError(f"YouTube download failed: {message}") from exc

        candidates = [
            p for p in folder.iterdir()
            if p.is_file() and p.name != "output.mp3"
        ]
        if not candidates:
            raise RuntimeError("yt-dlp did not produce a downloadable media file.")
        run_ffmpeg(candidates[0], output, quality)
        data = output.read_bytes()

    return data, f"{safe_name(title)}.mp3"


st.set_page_config(
    page_title=f"MELVOX {APP_VERSION}",
    page_icon="assets/favicon.svg",
    layout="wide",
    initial_sidebar_state="collapsed",
)

logo_path = Path(__file__).with_name("assets") / "melvox-logo.svg"
logo_uri = ""
if logo_path.is_file():
    logo_uri = base64.b64encode(logo_path.read_bytes()).decode("ascii")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root {
  --bg: #080a10; --panel: rgba(18,21,31,.82); --panel-2: #11141d;
  --line: rgba(255,255,255,.085); --text: #f6f7fb; --muted: #9298a8;
  --violet: #8b5cf6; --cyan: #52d3e5;
}
html, body, [class*="css"] { font-family: "DM Sans", sans-serif; }
.stApp {
  background:
    radial-gradient(circle at 14% 12%, rgba(116,78,226,.16), transparent 27rem),
    radial-gradient(circle at 88% 24%, rgba(47,180,202,.09), transparent 24rem),
    var(--bg);
  color: var(--text);
}
[data-testid="stHeader"] { background: transparent; height: 3.5rem; }
[data-testid="stToolbar"] { right: 1rem; }
.block-container { max-width: 1120px; padding: 1.2rem 3rem 3rem; }
#MainMenu, footer { visibility: hidden; }
.nav {
  height: 64px; display:flex; align-items:center; justify-content:space-between;
  border-bottom: 1px solid var(--line); margin-bottom: 46px;
}
.brand-logo { height:46px; width:auto; display:block; }
.nav-status { color:#aeb5c5; font-size:12px; border:1px solid var(--line); border-radius:99px; padding:8px 12px; }
.status-dot { display:inline-block; width:7px; height:7px; border-radius:50%; background:#63dfa3; margin-right:7px; box-shadow:0 0 9px #63dfa3; }
.hero { text-align:center; max-width:740px; margin:0 auto 38px; }
.eyebrow { color:#aaa2ff; font-size:11px; letter-spacing:.22em; font-weight:700; }
.hero h1 {
  font:800 58px/1.02 "Manrope"; letter-spacing:-.045em; margin:16px 0 14px;
}
.gradient-text { background:linear-gradient(90deg,#a990ff 10%,#67d9e8); -webkit-background-clip:text; color:transparent; }
.hero p { color:var(--muted); line-height:1.7; max-width:590px; margin:auto; font-size:15px; }
[data-testid="stVerticalBlockBorderWrapper"] {
  border:1px solid var(--line)!important; border-radius:24px!important;
  background:linear-gradient(145deg,rgba(24,27,40,.94),rgba(13,15,24,.94))!important;
  box-shadow:0 30px 100px rgba(0,0,0,.38)!important; padding:24px!important;
  backdrop-filter:blur(18px)!important;
}
.section-label { color:#8f96a8; font-size:10px; letter-spacing:.18em; font-weight:700; margin-bottom:8px; }
div[data-baseweb="tab-list"] {
  background:#0b0d15!important; border-radius:12px!important; padding:5px!important;
  border:1px solid rgba(255,255,255,.055);
}
button[data-baseweb="tab"] { height:42px!important; border-radius:8px!important; font-weight:600!important; }
[data-testid="stTabs"] [role="tabpanel"] { padding-top:20px; }
[data-testid="stFileUploader"] section {
  border:1px dashed rgba(171,159,255,.38)!important; border-radius:16px!important;
  background:rgba(10,12,20,.48)!important; min-height:190px;
}
[data-testid="stFileUploader"] section:hover { border-color:#9a87ff!important; background:rgba(31,27,58,.42)!important; }
[data-testid="stFileUploaderDropzone"] { min-height:170px; }
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
  background:#0b0e18!important; border:1px solid rgba(255,255,255,.12)!important;
  border-radius:11px!important; color:white!important;
}
.stTextInput input:focus { border-color:#8b72ff!important; box-shadow:0 0 0 2px rgba(139,114,255,.13)!important; }
.stButton > button, .stDownloadButton > button {
  border:0!important; border-radius:11px!important; min-height:48px;
  background:linear-gradient(100deg,#9278f8,#50cbe2)!important;
  color:#080a12!important; font-weight:800!important;
  box-shadow:0 10px 28px rgba(105,91,224,.22)!important;
}
.stButton > button:hover, .stDownloadButton > button:hover { filter:brightness(1.08); transform:translateY(-1px); }
.feature-row { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:18px 0 8px; }
.feature { border:1px solid var(--line); background:rgba(13,16,25,.72); border-radius:14px; padding:16px; }
.feature strong { display:block; font-size:13px; margin:8px 0 4px; }
.feature span { color:var(--muted); font-size:11px; line-height:1.5; display:block; }
.feature-icon { color:#aaa0ff; font-size:18px; }
.footer { color:#687187; font-size:11px; display:flex; justify-content:space-between; margin-top:30px; }
[data-testid="stAlert"] { border-radius:12px; }
@media (max-width: 700px) {
  .block-container { padding:1rem 1rem 2rem; }
  .nav { margin-bottom:32px; }
  .hero h1 { font-size:42px; }
  [data-testid="stVerticalBlockBorderWrapper"] { padding:15px!important; border-radius:18px!important; }
  .feature-row { grid-template-columns:1fr; }
  .footer { flex-direction:column; gap:8px; }
}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="nav">
  <div class="brand"><img class="brand-logo" src="data:image/svg+xml;base64,{logo_uri}" alt="MELVOX"></div>
  <div class="nav-status"><span class="status-dot"></span>Premium converter · v{APP_VERSION}</div>
</div>
<div class="hero">
  <div class="eyebrow">YOUR PERSONAL AUDIO STUDIO</div>
  <h1>Sound better.<br><span class="gradient-text">Convert smarter.</span></h1>
  <p>Turn your permitted media and YouTube links into polished MP3 audio, quickly and beautifully.</p>
</div>
""", unsafe_allow_html=True)

with st.container(border=True):
    quality = st.selectbox("MP3 quality", QUALITIES, index=1, format_func=lambda value: f"{value} kbps")
    source_tab, url_tab = st.tabs(["↥  Upload file", "↗  YouTube URL"])

    with source_tab:
        uploaded_file = st.file_uploader(
            "Choose an audio or video file",
            type=["mp3", "wav", "m4a", "aac", "flac", "ogg", "opus", "mp4", "webm", "mov", "mkv", "avi"],
            label_visibility="collapsed",
        )
        if uploaded_file is not None:
            if uploaded_file.size > MAX_UPLOAD_BYTES:
                st.error("File is larger than the 200 MB limit.")
            else:
                st.caption(f"{uploaded_file.name} · {uploaded_file.size / 1024 / 1024:.1f} MB")
                if st.button("Convert to MP3", type="primary", use_container_width=True):
                    try:
                        with st.spinner("Converting on the server…"):
                            data, filename = convert_upload(uploaded_file, quality)
                        st.success("Your MP3 is ready.")
                        st.download_button("Download MP3", data=data, file_name=filename, mime="audio/mpeg", use_container_width=True)
                    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
                        st.error(f"Conversion failed: {exc}")

    with url_tab:
        url = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...")
        if st.button("Convert URL to MP3", type="primary", use_container_width=True):
            if not url.strip():
                st.error("Please enter a YouTube URL.")
            else:
                try:
                    with st.spinner("Fetching and converting…"):
                        data, filename = convert_youtube(url.strip(), quality)
                    st.success("Your MP3 is ready.")
                    st.download_button("Download MP3", data=data, file_name=filename, mime="audio/mpeg", use_container_width=True)
                except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired, yt_dlp.utils.DownloadError) as exc:
                    st.error(f"Conversion failed: {exc}")

st.markdown("""
<div class="feature-row">
  <div class="feature"><div class="feature-icon">✦</div><strong>Premium quality</strong><span>Choose the bitrate that fits your listening experience.</span></div>
  <div class="feature"><div class="feature-icon">⌁</div><strong>Fast processing</strong><span>Native FFmpeg conversion with a clean, focused workflow.</span></div>
  <div class="feature"><div class="feature-icon">◈</div><strong>Privacy-minded</strong><span>Temporary files are removed after processing.</span></div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="footer">
  <span>© MELVOX</span>
  <span>Use responsibly. Respect copyright and platform terms.</span>
</div>
""", unsafe_allow_html=True)
