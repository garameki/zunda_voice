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
import urllib.request
import urllib.parse
import json
import os
import time

# 保存先フォルダ
OUTPUT_DIR = "raw_voices"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ずんだもん（ノーマル）のスタイルID = 3
SPEAKER_ID = 3
BASE_URL = "http://127.0.0.1:50021"

# 生成する88個のリスト（Androidのres/raw用に小文字英数字とアンダースコアのみ）
voices = {
    "jihou_prefix": "ただいまの時刻は、",
    "jihou_suffix": "なのだ。",
}

# 0時〜23時（24個）
for h in range(24):
    voices[f"hour_{h:02d}"] = f"{h}時、"

# 00分〜59分（60個）
for m in range(60):
    if m == 0:
        voices["min_00"] = "ちょうど"
    else:
        voices[f"min_{m:02d}"] = f"{m}分"

# おまけ：時間帯ごとの挨拶（2個） -> 合計88個
voices["greet_morning"] = "おはようなのだ！"
voices["greet_night"] = "もう夜遅いのだ。"

def synthesize(text, filename):
    # 1. 音声合成用のクエリを作成
    query_params = urllib.parse.urlencode({"text": text, "speaker": SPEAKER_ID})
    req = urllib.request.Request(f"{BASE_URL}/audio_query?{query_params}", method="POST")
    with urllib.request.urlopen(req) as res:
        query_data = json.loads(res.read().decode("utf-8"))

    # 必要に応じて読み上げ速度を微調整（1.0が標準、少し早口なら1.05など）
    query_data["speedScale"] = 1.0

    # 2. WAVデータを生成
    synth_params = urllib.parse.urlencode({"speaker": SPEAKER_ID})
    req = urllib.request.Request(
        f"{BASE_URL}/synthesis?{synth_params}",
        data=json.dumps(query_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    filepath = os.path.join(OUTPUT_DIR, f"{filename}.wav")
    with urllib.request.urlopen(req) as res:
        with open(filepath, "wb") as f:
            f.write(res.read())
    print(f"生成完了: {filename}.wav ({text})")

if __name__ == "__main__":
    print(f"合計 {len(voices)} 個の音声を生成します...")
    for name, text in voices.items():
        synthesize(text, name)
        time.sleep(0.05) # 負荷軽減のため少し待機
    print(f"\nすべて完了しました！ '{OUTPUT_DIR}' フォルダを確認してください。")
