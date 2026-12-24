"""Bounded local video OCR. No network, no transcription, no external service."""
from __future__ import annotations
import json,math,shutil,subprocess,tempfile
from pathlib import Path
EXTS={".mp4",".mov",".mkv",".webm",".avi"}
LIMIT=25*1024*1024
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)
def run(args,timeout):
    try:r=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,shell=False,timeout=timeout,creationflags=FLAGS)
    except (OSError,subprocess.TimeoutExpired):raise ValueError("Leitura local do vídeo indisponível ou acima do tempo limite.")
    if r.returncode:raise ValueError("Vídeo inválido ou contêiner não suportado pelo decodificador local.")
    return r.stdout
def mine_video(raw,ext,ocr):
    if ext not in EXTS or not 0<len(raw)<=LIMIT:raise ValueError("Vídeo inválido ou acima de 25 MiB.")
    ff=shutil.which("ffmpeg");probe=shutil.which("ffprobe")
    if not ff or not probe:raise ValueError("FFmpeg/ffprobe locais indisponíveis. Nenhum arquivo foi enviado.")
    with tempfile.TemporaryDirectory(prefix="ccs-video-ocr-") as td:
        source=Path(td)/("fonte"+ext); source.write_bytes(raw)
        data=run([probe,"-v","error","-protocol_whitelist","file,pipe","-format_whitelist","mov,matroska,webm,avi","-show_entries","format=duration:stream=codec_type","-of","json",str(source)],12)
        meta=json.loads(data);duration=float(meta.get("format",{}).get("duration",0))
        if not math.isfinite(duration) or not 0<duration<=600 or not any(s.get("codec_type")=="video" for s in meta.get("streams",[])):raise ValueError("Vídeo deve ter faixa visual e duração até 10 minutos.")
        times=[round(duration*(i+.5)/min(8,max(1,math.ceil(duration/2))),3) for i in range(min(8,max(1,math.ceil(duration/2))))]
        texts=[];seen=set();warnings=[]
        for i,stamp in enumerate(times):
            frame=Path(td)/("quadro-"+str(i)+".png")
            try:
                run([ff,"-nostdin","-v","error","-protocol_whitelist","file,pipe","-format_whitelist","mov,matroska,webm,avi","-ss",str(stamp),"-i",str(source),"-map","0:v:0","-frames:v","1","-vf","scale=1280:720:force_original_aspect_ratio=decrease","-an","-sn","-dn","-threads","1",str(frame)],15)
                text=ocr(frame.read_bytes()).strip()
                if text and text not in seen:
                    seen.add(text);texts.append(f"[{stamp:.3f}s] {text[:10000]}")
                elif not text:warnings.append(f"Quadro {stamp:.3f}s sem texto reconhecido")
            except (ValueError,OSError):warnings.append(f"Quadro {stamp:.3f}s não extraído")
        if not texts:raise ValueError("Nenhum texto OCR reconhecido nas amostras do vídeo: forneça transcrição textual.")
        return "\n\n".join(texts),["Análise parcial: no máximo 8 quadros amostrados; áudio não transcrito; nenhuma interpretação semântica."]+warnings
