"""Compare synchronized keyboard runs, preserving spatial registration and the HD engine mix."""

from pathlib import Path
import argparse, json, subprocess, os
from share import ROOT, KAR, WORK


def probe(path):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-select_streams", "v:0", "-of", "json", str(path)]
        )
    )["streams"][0]
    return tuple(str(info[k]) for k in ("width", "height", "avg_frame_rate", "nb_frames"))


def compare(old, new, out, seconds):
    assert probe(old) == probe(new) == ("1920", "1080", "60/1", "1620")
    font = os.getenv("KAR_FONT", "/System/Library/Fonts/STHeiti Medium.ttc")

    def label(title, color, x):
        return (
            "drawtext=fontfile='"
            + font
            + "':text='"
            + title
            + "':fontsize=30:fontcolor="
            + color
            + ":box=1:boxcolor=0x101915@0.88:boxborderw=11|20|11|20:x="
            + x
            + ":y=139"
        )

    # Move only the binary matte. Pixels on each side come from the exact same
    # frame, with no flow interpolation, scaling or horizontal image motion.
    seam = "W*(.5+.38*cos(2*PI*(t-.18)/6.68))"
    parts = [
        "color=size=1920x1080:rate=60:duration=27,format=yuv420p,lutyuv=y=0:u=0:v=0[dark]",
        "color=size=1920x1080:rate=60:duration=27,format=yuv420p,lutyuv=y=255:u=255:v=255[white]",
        f"[dark][white]overlay=x='{seam}':y=0:shortest=1:format=yuv420[matte]",
        "[0:v]setpts=PTS-STARTPTS,format=yuv420p[original]",
        "[1:v]setpts=PTS-STARTPTS,format=yuv420p[detail]",
        "[original][detail][matte]maskedmerge=planes=7[split]",
        "color=color=0xebf1db:size=4x1080:rate=60:duration=27[rule]",
        f"[split][rule]overlay=x='{seam}-2':y=0:shortest=1,"
        + label("精修前", "white", "58")
        + ","
        + label("精修后", "0xdcff73", "w-tw-58")
        + "[out]",
    ]
    temp = WORK / "matched-video.mp4"
    args = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-filter_complex_threads",
        "3",
        "-threads",
        "3",
        "-i",
        str(old),
        "-threads",
        "3",
        "-i",
        str(new),
        "-t",
        str(seconds),
        "-filter_complex",
        ";".join(parts),
        "-map",
        "[out]",
        "-map",
        "1:a:0",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "medium",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-maxrate",
        "28M",
        "-bufsize",
        "48M",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    subprocess.run(args, check=True)
    assert probe(temp)[:3] == ("1920", "1080", "60/1")
    temp.replace(out)
    print(out, probe(out), out.stat().st_size)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path, nargs="?", default=KAR / "work/detail/before/Karussell-Drive.mp4")
    cli.add_argument("--smoke", action="store_true")
    args = cli.parse_args()
    compare(
        args.before,
        ROOT / "Play/Karussell-Drive.mp4",
        WORK / "split-sample.mp4" if args.smoke else ROOT / "Play/Karussell-Compare.mp4",
        2 if args.smoke else 25.34,
    )
