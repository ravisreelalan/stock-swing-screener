# Swing Screener — Web App

A single-file mobile-friendly web app version of the screener, ready to wrap
into a sideloadable Android APK.

## Run it locally first

Just open `index.html` in a phone or desktop browser. No build step needed.

⚠️ **About the data source:** the app fetches Yahoo Finance data through a
public CORS proxy (`corsproxy.io`), since browsers block direct cross-origin
calls to Yahoo's API. Public proxies can be slow, rate-limited, or go down.
For anything beyond casual use, swap in your own proxy — see "Data reliability"
below.

## Wrapping into a sideloadable APK

You have two solid free options. Both need to run on your machine (this
environment has no Android build tools or network access).

### Option A — PWABuilder (easiest, no coding)

1. Host `index.html` somewhere reachable by a URL — the quickest way is
   GitHub Pages: in the repo, go to **Settings → Pages**, set source to the
   `main` branch `/webapp` folder, save. You'll get a URL like
   `https://yourname.github.io/stock-swing-screener/`.
2. Go to https://www.pwabuilder.com, paste that URL, click **Start**.
3. Once it analyzes the site, go to the **Android** package option and click
   **Generate**. It builds a signed APK you can download directly.
4. Transfer the APK to your phone and install it (you'll need to allow
   "install unknown apps" for your file manager or browser in Android settings).

### Option B — Capacitor (more control, requires Node + Android Studio)

```bash
npm install -g @capacitor/cli
mkdir screener-app && cd screener-app
npm init -y
npm install @capacitor/core @capacitor/android
npx cap init "Swing Screener" "com.yourname.swingscreener"
# copy index.html into a "www" folder
mkdir www && cp ../index.html www/
npx cap add android
npx cap sync
npx cap open android
```

This opens the project in Android Studio, where you can **Build → Build
Bundle(s) / APK(s) → Build APK(s)**. The output APK will be under
`android/app/build/outputs/apk/`.

## Data reliability (optional upgrade)

Public CORS proxies aren't meant for sustained use. If the app feels flaky:

- Swap `PROXY` in `index.html` for your own tiny proxy (a Cloudflare Worker
  or a one-file Node/Express server both work well and are free-tier
  friendly), or
- Self-host a small backend that calls Yahoo Finance server-side (no CORS
  issue there) and has the app call your backend instead.

## Notes

- All screening logic (SMA, RSI, pullback %, volume filter) mirrors the
  Python `screener.py` in the repo root, so results should match.
- This is a technical filter, not a recommendation engine. See the main
  repo README for the full disclaimer.
