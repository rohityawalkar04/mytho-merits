import subprocess, json
from pathlib import Path

def run(cmd):
    subprocess.run(cmd,check=True)

def render(images, narration_audio, output: Path, width=1080, height=1920, fps=30):
    output.parent.mkdir(parents=True,exist_ok=True)
    work=output.parent/"render_parts"; work.mkdir(exist_ok=True)
    clips=[]
    for i,img in enumerate(images):
        clip=work/f"scene_{i:02d}.mp4"
        frames=6*fps
        # Opening push-in is deliberately stronger; later scenes alternate direction/speed.
        if i==0:
            zoom="min(zoom+0.0028,1.16)"
        elif i%3==0:
            zoom="min(zoom+0.0012,1.08)"
        else:
            zoom="min(zoom+0.0008,1.06)"
        x="iw/2-(iw/zoom/2)" if i%2==0 else "(iw-iw/zoom)"
        y="ih/2-(ih/zoom/2)" if i%2==0 else "(ih-ih/zoom)"
        vf=(f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},zoompan=z='{zoom}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={fps},"
            "eq=saturation=1.08:contrast=1.04,format=yuv420p")
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-t","6","-vf",vf,
             "-an","-c:v","libx264","-preset","medium","-crf","20",str(clip)])
        clips.append(clip)
    concat=work/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips))
    silent=work/"silent.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(silent)])
    # Fit the continuous Hindi narration once across the full reel (not repeated per scene).
    run(["ffmpeg","-y","-i",str(silent),"-i",str(narration_audio),"-map","0:v:0","-map","1:a:0",
         "-af","apad","-shortest","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output)])
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(output)],
        check=True,capture_output=True,text=True)
    duration=float(json.loads(probe.stdout)["format"]["duration"])
    if duration<55 or duration>65: raise RuntimeError(f"Rendered duration out of range: {duration:.1f}s")
    return duration
