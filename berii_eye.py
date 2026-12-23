import base64
import json
import re
import subprocess
import urllib.request

import cv2

MODEL = "berii-ai"
VOICE = "/usr/share/hts-voice/mei/mei_happy.htsvoice"
DICTIONARY = "/var/lib/mecab/dic/open-jtalk/naist-jdic"


def capture():
    camera = cv2.VideoCapture(0)
    for _ in range(30):
        ok, frame = camera.read()
    camera.release()
    if not ok:
        raise RuntimeError("カメラから画像を取れませんでした")
    frame = cv2.convertScaleAbs(frame, alpha=1.6, beta=30)
    cv2.imwrite("/tmp/berii_eye.jpg", frame)
    ok, encoded = cv2.imencode(".jpg", frame)
    if not ok:
        raise RuntimeError("画像を変換できませんでした")
    return base64.b64encode(encoded.tobytes()).decode("utf-8")


def ask_berii(question, image):
    data = json.dumps(
        {"model": MODEL, "prompt": "添付画像をよく見て、写っている人や物を具体的に答えてください。分からないものは作らないでください。質問: " + question, "images": [image], "stream": False}
    ).encode("utf-8")
    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        return json.load(response)["response"].strip()


def speak(text):
    sentences = [s for s in re.split(r"(?<=[。！？])", text.replace("\n", "")) if s]
    for sentence in sentences:
        clean = re.sub(r"[〜~*#`_>\[\]{}|\\]", "", sentence)
        clean = re.sub(r"[^\u0020-\u007e\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]", "", clean)
        subprocess.run(
            ["open_jtalk", "-x", DICTIONARY, "-m", VOICE, "-ow", "/tmp/berii.wav"],
            input=clean.encode("utf-8"),
            check=True,
        )
        subprocess.run(["aplay", "-D", "plughw:3,0", "/tmp/berii.wav"], check=True)


print("ベリィに目をつけました。終了は Ctrl+C")
try:
    while True:
        question = input("あなた: ").strip()
        if not question:
            continue
        print("見ています...")
        answer = ask_berii(question, capture())
        print("ベリィ:", answer)
        speak(answer)
except KeyboardInterrupt:
    print("\n終了します")
