import subprocess, json
from pathlib import Path

def run(cmd):
    subprocess.run(cmd,check=True)

def _srt_time(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def render(images, narration_audio, output: Path, scenes, width=1080, height=1920, fps=30):
    output.parent.mkdir(parents=True,exist_ok=True)
    work=output.parent/"render_parts"; work.mkdir(exist_ok=True)
    clips=[]
    for i,img in enumerate(images):
        clip=work/f"scene_{i:02d}.mp4"
        frames=6*fps
        # Strong opening push-in; later scenes alternate pan direction and motion speed.
        if i==0: zoom="min(zoom+0.0028,1.16)"
        elif i%3==0: zoom="min(zoom+0.0012,1.08)"
        else: zoom="min(zoom+0.0008,1.06)"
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
    # Scene-timed Hindi subtitles, burned into the final vertical video.
    srt=work/"captions.srt"
    entries=[]
    for i,scene in enumerate(scenes):
        entries.append(f"{i+1}\n{_srt_time(i*6)} --> {_srt_time((i+1)*6-0.15)}\n{scene['narration']}\n")
    srt.write_text("\n".join(entries),encoding="utf-8")
    escaped=str(srt.resolve()).replace("\\","/").replace(":","\\:")
    vf=f"subtitles='{escaped}':force_style='FontName=Noto Sans Devanagari,FontSize=16,Outline=2,Shadow=1,Alignment=2,MarginV=150'"
    captioned=work/"captioned.mp4"
    run(["ffmpeg","-y","-i",str(silent),"-vf",vf,"-c:v","libx264","-preset","medium","-crf","20",str(captioned)])
    # Mux the single continuous narration once; never repeat it per scene.
    run(["ffmpeg","-y","-i",str(captioned),"-i",str(narration_audio),"-map","0:v:0","-map","1:a:0",
         "-af","apad","-shortest","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output)])
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(output)],
        check=True,capture_output=True,text=True)
    duration=float(json.loads(probe.stdout)["format"]["duration"])
    if duration<55 or duration>65: raise RuntimeError(f"Rendered duration out of range: {duration:.1f}s")
    return duration
