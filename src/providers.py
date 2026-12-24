import os, time, requests
from pathlib import Path

FAL_QUEUE="https://queue.fal.run"

def fal_generate_image(prompt: str, out_path: Path, seed: int):
    # FLUX.2 text-to-image endpoint. Reference editing is outside the ₹20 cap.
    model=os.getenv("FAL_IMAGE_MODEL","fal-ai/flux-2")
    payload={"prompt":prompt,"image_size":{"width":576,"height":1024},"num_images":1,"seed":seed,"output_format":"jpeg"}
    start=requests.post(f"{FAL_QUEUE}/{model}",headers={"Authorization":f"Key {os.environ['FAL_KEY']}","Content-Type":"application/json"},json=payload,timeout=60)
    start.raise_for_status()
    body=start.json()
    status_url=body.get("status_url"); response_url=body.get("response_url")
    if not status_url or not response_url: raise RuntimeError(f"Unexpected fal queue response: {body}")
    deadline=time.time()+300
    while time.time()<deadline:
        status=requests.get(status_url,headers={"Authorization":f"Key {os.environ['FAL_KEY']}"},timeout=30)
        status.raise_for_status()
        state=status.json().get("status")
        if state=="COMPLETED": break
        if state in ("FAILED","CANCELLED"): raise RuntimeError(f"fal generation {state}")
        time.sleep(2)
    else: raise TimeoutError("fal image generation timed out")
    result=requests.get(response_url,headers={"Authorization":f"Key {os.environ['FAL_KEY']}"},timeout=60)
    result.raise_for_status()
    images=result.json().get("images") or []
    if not images or not images[0].get("url"): raise RuntimeError("fal returned no image URL")
    img=requests.get(images[0]["url"],timeout=90)
    img.raise_for_status()
    out_path.parent.mkdir(parents=True,exist_ok=True)
    out_path.write_bytes(img.content)

def sarvam_tts(text: str, out_path: Path):
    key=os.environ["SARVAM_API_KEY"]
    model=os.getenv("SARVAM_TTS_MODEL","bulbul:v4-flash")
    speaker=os.getenv("SARVAM_SPEAKER","nachiket_hi_devotional")
    sample_rate=int(os.getenv("SARVAM_SPEECH_SAMPLE_RATE","24000"))
    if len(text)>2500: raise ValueError("Sarvam REST TTS accepts at most 2,500 characters per request")
    # Keep the REST response as WAV for the existing FFmpeg pipeline. The selected
    # speaker/model/sample-rate match the Sarvam streaming example's voice settings.
    payload={"text":text,"language_code":"hi-IN","speaker":speaker,"model":model,
             "enable_preprocessing":True,"speech_sample_rate":sample_rate,"output_audio_codec":"wav"}
    r=requests.post("https://api.sarvam.ai/text-to-speech",
       headers={"api-subscription-key":key,"Content-Type":"application/json"},
       json=payload,timeout=90)
    r.raise_for_status()
    data=r.json()
    audios=data.get("audios") or []
    if not audios: raise RuntimeError(f"Sarvam returned no audio: {data}")
    import base64
    out_path.parent.mkdir(parents=True,exist_ok=True)
    out_path.write_bytes(base64.b64decode(audios[0]))
