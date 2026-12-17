from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
import json
import re
import subprocess
import wave

src=Path(__file__).resolve().parent
out=src.parent
work=out/".work"
work.mkdir(exist_ok=True)
chapters=json.loads((src/"chapters.json").read_text(encoding="utf-8"))
subprocess.run(["powershell.exe","-NoProfile","-ExecutionPolicy","Bypass","-File",str(src/"voice.ps1"),
                str(src/"chapters.json"),str(work)],check=True)
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
screen=out.parent/"screenshots"
fontroot=Path("C:/Windows/Fonts")

def font(size, bold=False):
    return ImageFont.truetype(str(fontroot/("segoeuib.ttf" if bold else "segoeui.ttf")),size)

def card(idx, chapter):
    heading, screenshot, subtitle, _=chapter
    image=Image.new("RGB",(1280,720),"#10121e")
    draw=ImageDraw.Draw(image)
    draw.rectangle((0,0,1279,6),fill="#b8a8fe")
    draw.text((42,25),"AGENTSPHERE  /  PROJECT TUTORIAL",font=font(15,True),fill="#c3b6ff")
    draw.text((42,52),heading,font=font(36,True),fill="#f8f6ff")
    draw.text((44,104),subtitle,font=font(17),fill="#b6b8d0")
    draw.text((1185,35),f"{idx+1:02d} / {len(chapters):02d}",font=font(14,True),fill="#b6b8d0",anchor="rt")
    draw.rounded_rectangle((40,146,1240,675),radius=13,fill="#1b1e30",outline="#363a59",width=2)
    if screenshot:
        shot=Image.open(screen/screenshot).convert("RGB")
        shot.thumbnail((1170,502),Image.Resampling.LANCZOS)
        image.paste(shot,((1280-shot.width)//2,158+(502-shot.height)//2))
    else:
        cells=[("Browser","Next.js + React"),("Business API","Node.js + Express"),("Data & search","PostgreSQL + pgvector"),
               ("Job scheduling","Redis + BullMQ"),("Processing","Python + FastAPI"),("Local model","Mock / OpenAI adapter")]
        for j,(label,value) in enumerate(cells):
            left=74+(j%3)*385
            top=212+(j//3)*205
            draw.rounded_rectangle((left,top,left+345,top+125),radius=13,fill="#272943",outline="#494568",width=2)
            draw.text((left+20,top+25),label,font=font(25,True),fill="#e5ddff")
            draw.text((left+20,top+69),value,font=font(20),fill="#c8c9dc")
        draw.text((74,626),"Express owns tenant authorization. FastAPI processes only the data sent to it.",
                  font=font(17),fill="#c8c9dc")
    draw.text((44,686),"Local walkthrough   /   Synthetic demonstration data",font=font(15),fill="#b6b8d0")
    path=work/f"{idx:02}.png"
    image.save(path)
    return path

def run(args):
    subprocess.run([ffmpeg,"-nostdin","-hide_banner","-loglevel","error","-y",*map(str,args)],check=True)

def stamp(seconds, full=False):
    total=round(seconds*1000)
    hours,rest=divmod(total,3600000)
    minutes,rest=divmod(rest,60000)
    sec,ms=divmod(rest,1000)
    return f"{hours:02}:{minutes:02}:{sec:02},{ms:03}" if full else f"{hours*60+minutes:02}:{sec:02}"

timeline, cues, concat = [], [], []
elapsed=0
for idx, chapter in enumerate(chapters):
    img=card(idx,chapter)
    audio=work/f"{idx:02}.wav"
    with wave.open(str(audio)) as wav:
        duration=wav.getnframes()/wav.getframerate()
    length=round(duration+0.6,3)
    clip=work/f"{idx:02}.mp4"
    run(["-loop","1","-framerate","24","-i",img,"-i",audio,"-af","apad","-t",length,
         "-c:v","libx264","-preset","ultrafast","-crf","21","-pix_fmt","yuv420p",
         "-c:a","aac","-ar","48000","-ac","2",clip])
    concat.append(f"file '{clip.name}'")
    timeline.append(f"{stamp(elapsed)} {chapter[0]}")
    sentences=re.split(r"(?<=[.!?])\s+",chapter[3])
    weighted=sum(len(s) for s in sentences)
    offset=elapsed
    for sentence in sentences:
        stop=offset+duration*len(sentence)/weighted
        cues.append(f"{len(cues)+1}\n{stamp(offset,True)} --> {stamp(stop,True)}\n{sentence}\n")
        offset=stop
    elapsed+=length
index=work/"segments.txt"
index.write_text("\n".join(concat)+"\n",encoding="utf-8")
video=out/"AgentSphere_YouTube_Tutorial.mp4"
run(["-f","concat","-safe","0","-i",index,"-c","copy","-movflags","+faststart",video])
(out/"AgentSphere_Captions.srt").write_text("\n".join(cues),encoding="utf-8")
(out/"YouTube_Description.txt").write_text(
    "Title: AgentSphere Tutorial | Build and Run a Multi-Tenant AI Workflow App\n\n"
    "Walk through AgentSphere's local architecture and see how to create an agent, index knowledge, "
    "publish a prompt revision, approve a workflow, and inspect the execution trace. "
    "The demo uses synthetic data and the local mock model.\n\nChapters\n"+
    "\n".join(timeline)+"\n\nCompanion guide: AgentSphere_Build_Guide.pdf\n",encoding="utf-8")
print(f"Rendered {len(chapters)} chapters, around {stamp(elapsed)}.")
