"""
================================================================================
ずんだもん時報アプリ用 音声アセット一括生成スクリプト (generate.py)
================================================================================

【作成の背景・目的】
Android時報通知アプリの実装にあたり、任意の時刻（0時00分〜23時59分）を
ずんだもんの声で読み上げるためのパーツ音声（WAV形式・全88個）を自動生成する。
※アプリ実行時に外部API通信を行わず、オフライン（res/raw）で高速・確実に
  連結再生できるようにするため、事前に全パターンのパーツを作成しておく設計。

【事前準備】
1. PCにインストールした「VOICEVOX」を起動したままにしておく。
   （VOICEVOX起動中、ローカルサーバー http://127.0.0.1:50021 が待機状態になる）
2. Python 3 が実行できる環境を用意する（標準ライブラリのみ使用・追加pip不要）。

【使い方・手順】
1. ターミナル（コマンドプロンプト / PowerShell）でこのスクリプトのあるフォルダへ移動
2. 以下を実行すると、同階層に `raw_voices` フォルダが作られ88個のWAVが保存される
   $ python generate.py
3. 生成された `raw_voices` 内の全 `.wav` ファイルを、Android Studioプロジェクトの
   `app/src/main/res/raw/` フォルダへコピーする。

【補足・カスタマイズ】
- 話者ID（SPEAKER_ID = 3）は「ずんだもん（ノーマル）」。
- 読み方やアクセントを直したい場合は、VOICEVOX画面上で自然な読みになるひらがな等を
  確認してから、下の `voices` 辞書のテキストを書き換えて再実行する。
- アプリ公開・配布時は「VOICEVOX:ずんだもん」のクレジット表記を行うこと。
================================================================================
"""
import json
import os
import urllib.parse
import urllib.request

# ずんだもん（ノーマル）のスタイルID = 3
#• WhiteCUL（ノーマル）: 23
#• WhiteCUL（たのしい）: 24
#• WhiteCUL（かなしい）: 25
#• WhiteCUL（びえーん）: 26
SPEAKER_ID = 24
charaname = "whitecul"
fileprefix = "cul_"

# 出力先フォルダ（スクリプトと同じ場所に raw_voices フォルダを作成）
# スクリプト自身の場所を基準にする
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "raw_voices", charaname)
os.makedirs(OUT_DIR, exist_ok=True)

BASE_URL = "http://127.0.0.1:50021"

# 生成する88個のリスト（ファイル名: 読み上げテキスト）
voices = {
    fileprefix+"greet": "よばれてとびでてじゃじゃじゃじゃーん。ごしゅじんさま、ごようでしょうか？",
    fileprefix+"suffix_set": "にせっとしました。３，２，１、すたーと！",
    fileprefix+"goodbye": "ようがないならかえります。またいつでもよんでください。",
    fileprefix+"notice": "あー、ごしゅじんさま、ごしゅじんさま、じかんでございます。じかんでございます。",
}

# 0時〜23時（24個）
for h in range(24):
    voices[fileprefix+f"h{h:02d}"] = f"{h}じかん"

# 0分〜59分（60個）
for m in range(60):
    voices[fileprefix+f"m{m:02d}"] = f"{m}分"

# 0秒〜59秒（60個）
for s in range(60):
    voices[fileprefix+f"s{s:02d}"] = f"{s}秒"

def synthesize(text: str, filepath: str):
    # 1. 音声合成用のクエリを作成
    query_params = urllib.parse.urlencode({"text": text, "speaker": SPEAKER_ID})
    req1 = urllib.request.Request(
        f"{BASE_URL}/audio_query?{query_params}", method="POST"
    )
    with urllib.request.urlopen(req1) as res1:
        query_data = json.loads(res1.read().decode("utf-8"))

    # 連結再生時に無音の「間」が長くなりすぎないよう前後の無音を短縮
    query_data["prePhonemeLength"] = 0.03
    query_data["postPhonemeLength"] = 0.03

    # 2. WAVデータを生成
    synth_params = urllib.parse.urlencode({"speaker": SPEAKER_ID})
    req2 = urllib.request.Request(
        f"{BASE_URL}/synthesis?{synth_params}",
        data=json.dumps(query_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req2) as res2:
        with open(filepath, "wb") as f:
            f.write(res2.read())

print(f"全 {len(voices)} 個の生成を開始します...")
for name, text in voices.items():
    out_path = os.path.join(OUT_DIR, f"{name}.wav")
    synthesize(text, out_path)
    print(f"生成完了: {name}.wav ({text})")

print("すべての音声ファイルの生成が完了しました！")

