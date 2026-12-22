import json
import re
import subprocess
import urllib.request

MODEL = "berii-ai"
VOICE = "/usr/share/hts-voice/mei/mei_happy.htsvoice"
DICTIONARY = "/var/lib/mecab/dic/open-jtalk/naist-jdic"


def ask_berii(text):
    data = json.dumps(
        {"model": MODEL, "prompt": text, "stream": False}
    ).encode("utf-8")
    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)["response"].strip()


def speak(text):
    # Open JTalkは改行があると最初の行しか読まないため、文ごとに分ける
    sentences = [s for s in re.split(r"(?<=[。！？])", text.replace("\n", "")) if s]
    for sentence in sentences:
        # 読み上げにくい記号・絵文字・Markdown記号を取り除く
        clean = re.sub(r"[〜~*#`_>\[\]{}|\\]", "", sentence)
        clean = re.sub(r"[^\u0020-\u007e\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]", "", clean)
        subprocess.run(
            [
                "open_jtalk",
                "-x", DICTIONARY,
                "-m", VOICE,
                "-ow", "/tmp/berii.wav",
            ],
            input=clean.encode("utf-8"),
            check=True,
        )
        subprocess.run(["aplay", "-D", "plughw:3,0", "/tmp/berii.wav"], check=True)


print("ベリィに話しかけてください。終了は Ctrl+C")
try:
    while True:
        question = input("あなた: ").strip()
        if not question:
            continue
        answer = ask_berii(question)
        print("ベリィ:", answer)
        speak(answer)
except KeyboardInterrupt:
    print("\n終了します")
