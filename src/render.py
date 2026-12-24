import subprocess, json
from pathlib import Path

def run(cmd):
    subprocess.run(cmd,check=True)

def render(images, audios, output: Path, width=1080, height=1920, fps=30):
    output.parent.mkdir(parents=True,exist_ok=True)
    work=output.parent/"render_parts"; work.mkdir(exist_ok=True)
    clips=[]
    for i,(img,audio) in enumerate(zip(images,audios)):
        clip=work/f"scene_{i:02d}.mp4"
        # Unique pan/zoom direction per scene. The opening has a faster push-in.
        frames=6*fps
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
        run(["ffmpeg","-y","-loop","1","-i",str(img),"-i",str(audio),"-t","6",
             "-vf",vf,"-af","apad=pad_dur=6","-shortest","-c:v","libx264","-preset","medium",
             "-crf","20","-c:a","aac","-b:a","128k",str(clip)])
        clips.append(clip)
    concat=work/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips))
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(output)])
    # Validate final file.
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(output)],
        check=True,capture_output=True,text=True)
    duration=float(json.loads(probe.stdout)["format"]["duration"])
    if duration<55 or duration>65: raise RuntimeError(f"Rendered duration out of range: {duration:.1f}s")
    return duration
