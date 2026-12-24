"""Silent synthetic clip, local-only OCR and provenance."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,base64,shutil,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"PROGRAMA_V1"))
from studio_feedback import mine
from PIL import Image,ImageDraw,ImageFont
with TemporaryDirectory(prefix="ccs-video-test-") as t:
    p=Path(t);im=Image.new("RGB",(1280,720),"white");draw=ImageDraw.Draw(im)
    font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",78)
    draw.text((100,300),"CATALOGO TESTE 123",fill="black",font=font);im.save(p/"frame.png")
    ff=shutil.which("ffmpeg")
    subprocess.run([ff,"-nostdin","-v","error","-loop","1","-i",str(p/"frame.png"),"-t","2","-r","12","-c:v","libx264","-pix_fmt","yuv420p","-an",str(p/"video.mp4")],check=True,capture_output=True)
    raw=(p/"video.mp4").read_bytes()
    result=mine("video.mp4",base64.b64encode(raw).decode())
    assert "CATALOGO" in result["texto"].upper() and "123" in result["texto"]
    assert "[1.000s]" in result["texto"]
    assert result["sha256"]==hashlib.sha256(raw).hexdigest()
    assert "parcial" in result["erro"].lower() and "não transcrito" in result["erro"].lower()
    print("4/4 silent video OCR, timestamp, digest, partial/no transcription warning")
