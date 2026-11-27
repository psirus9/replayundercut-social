# Templates

Working examples for Replay Undercut posts. Copy one, change the content, render.

- carousel-*.html: 1080x1350 slides, one <section class="s" id="sN"> per slide. Render with render_carousel.py <html> <slide count> <outdir>.
- reel-*.html: 1080x1920, exposes render(t) for time t in seconds. Record frames with record_reel.py (edit paths and duration), then:
  ffmpeg -framerate 30 -i frames/f%04d.jpg -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -movflags +faststart out.mp4
- Fonts: the HTML loads ../fonts/... Get them with: mkdir fonts && cd fonts && npm pack @fontsource-variable/archivo @fontsource/dm-mono && for f in *.tgz; do tar xzf $f --one-top-level; done
- Renders with Playwright and /usr/bin/google-chrome.
- Make frame 0 of a Reel fully visible (it becomes the cover). Keep text clear of the stripes and inside x 96 to 840.
- Always white background. Navy #0B1F4D, sky #3FA9F5, sky ink #1F6FB8, muted #4A5A78. Verdict colours only for verdicts: Must Watch #5B0FB8, Worth It #0F7A37, Snoozer #8F5400.

## Race data rule
Never count passes or lead changes from end-of-lap positions (Jolpica/Ergast). They miss mid-lap passes: the 2026 Las Vegas GP shows 8 lead changes that way, but race reports give 35. Use OpenF1 timestamped position and overtakes data, check totals against two race reports, and use lap-end data only for pit stops, retirements and classification.
