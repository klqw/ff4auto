from capture import get_active_window, capture_window

import time
import pyautogui as pg
import keyboard
import argparse
import csv
from pathlib import Path
from datetime import datetime
from PIL import Image

# =========================
# 設定
# =========================

# 引数設定
parser = argparse.ArgumentParser(
  description="FF4PR 自動アラーム狩りツール"
)

parser.add_argument(
  "--mode",
  choices=["rapid", "stats"],
  default="rapid",
  help="動作モード (rapid: 連射, stats: 統計)"
)
parser.add_argument(
  "--area",
  type=int,
  choices=range(1, 9),
  required=True,
  help="エリア選択 (1: 地上 (平原), 2: ホブスの山, 3: 試練の山, 4: 磁力の洞窟, 5: エブラーナの洞窟, 6: 幻獣の洞窟, 7: 月の地下渓谷 (上層), 8: 月の地下渓谷 (下層))"
)
parser.add_argument(
  "--count",
  type=int,
  choices=range(1,99),
  default=1,
  metavar="1-98",
  help="戦闘回数 (1~98 デフォルト: 1)"
)
args = parser.parse_args()

if not args.mode and not args.area:
  parser.error("動作モード (rapid または stats) と エリア選択 (1 から 8) と 戦闘回数 (1 から 98) を指定してください")


BATTLE_COUNT = args.count   # 戦闘回数
BATTLE_WAIT = 20.0          # 戦闘終了までの待機秒数
KEY_INTERVAL = 0.4          # キー入力間隔
START_WAIT = 5              # 開始までの猶予
STOP_KEY = "f8"             # 緊急停止キー

# 動作モード
MODE = "rapid" if args.mode == "rapid" else "stats"

# エリア選択
AREA = args.area

# アラーム使用までのキー操作
MENU_KEYS = [
  "tab",
  "enter",
  "enter",
  "enter",
]

# 連射モード用キー操作
RESULT_RAPID_KEYS = [
  "enter",
  "enter",
  "enter",
]

# 統計モード用キー操作
# 経験値・ギル画面を送る
RESULT_EXP_KEYS = [
  "enter",
]

# 入手アイテム画面を閉じる
RESULT_ITEM_KEYS = [
  "enter",
]

# マウスを画面左上に移動しても緊急停止
pg.FAILSAFE = True

# ディレクトリ設定
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
ITEM_DIR = IMAGE_DIR / "items"

# 検出用画像
RESULT_IMAGES = [
  IMAGE_DIR / f"result_{AREA}.png",
  IMAGE_DIR / f"result_{AREA}_back.png",
]

# 入手アイテム画面
ITEM_RESULT_IMAGE = IMAGE_DIR / "item_result.png"

# アイテム名の切り抜き
TARGET_ITEMS = {
  "ピンクのしっぽ": "images/items/pink_tail.png",
  "銀のリンゴ": "images/items/silver_apple.png",
  "金のリンゴ": "images/items/golden_apple.png",
  "ソーマの雫": "images/items/soma_drop.png",
}

# Trueならレアアイテム入手時に停止
STOP_ON_RARE_ITEM = False

# レアアイテムの集計
item_counts = {name: 0 for name in TARGET_ITEMS}

hwnd = None

# =========================
# 共通処理
# =========================

def check_stop():
  """緊急停止チェック"""
  if keyboard.is_pressed(STOP_KEY):
    raise KeyboardInterrupt

def wait(seconds):
  """緊急停止可能な待機処理"""
  end_time = time.monotonic() + seconds

  while time.monotonic() < end_time:
    check_stop()
    time.sleep(0.1)

def press(key):
  """キー入力"""
  check_stop()

  pg.keyDown(key)

  try:
    time.sleep(0.08)
  finally:
    pg.keyUp(key)

def press_sequence(keys):
  """複数のキーを順番に入力"""
  for key in keys:
    press(key)

def wait_for_image(
    image_paths,
    timeout=100,
    interval=0.5,
    confidence=0.9,
    region=None
):
  """指定した画像のいずれかがゲーム画面内に出現するまで待機する"""

  # 単一パスの場合はリストに変換
  if isinstance(image_paths, (str, Path)):
    image_paths = [image_paths]

  # 検出用画像を事前に読み込む
  templates = {}

  for image_path in image_paths:
    # 検出用画像の読み込み
    with Image.open(image_path) as img:
      templates[image_path] = img.convert("RGB")

  start = time.monotonic()

  while time.monotonic() - start < timeout:
    check_stop()

    # ゲーム画面のキャプチャ
    screenshot = capture_window(hwnd)
    sw, sh = screenshot.size

    # 検索範囲のサイズ
    if region is not None:
      x, y, rw, rh = region
      sw = max(0, min(sw, x + rw) - x)
      sh = max(0, min(sh, y + rh) - y)

    # 各テンプレート画像と照合
    for image_path, template in templates.items():
      tw, th = template.size
      # 画像サイズのチェック
      if tw > sw or th > sh:
        raise RuntimeError(
          f"検出用画像のサイズが大きすぎます\n"
          f"画像: {image_path}\n"
          f"検出用画像: {tw}x{th}\n"
          f"検索範囲: {sw}x{sh}"
        )

      try:
        position = pg.locate(
          template,
          screenshot,
          confidence=confidence,
          region=region
        )

        if position is not None:
          print(f"画像検出: {Path(image_path).name}")
          return True

      except pg.ImageNotFoundException:
        continue

    wait(interval)

  return False

# =========================
# 戦闘処理
# =========================

def use_alarm():
  """アラームを使用する"""
  press_sequence(MENU_KEYS)

def battle():
  """リザルト画面が表示されるまで戦闘する"""
  wait(3)

  print("戦闘中...")

  if not wait_for_image(RESULT_IMAGES):
    capture_window(hwnd).save(
      IMAGE_DIR / "debug_result.png"
    )
    raise RuntimeError(
      "リザルト画面の検出に失敗しました"
    )
  print("リザルト画面検出")

def detect_items():
  """リザルト画面から対象アイテムを検出する"""
  screenshot = capture_window(hwnd)
  detected = []

  for item_name, image_path in TARGET_ITEMS.items():
    try:
      position = pg.locate(
        image_path,
        screenshot,
        confidence=0.95
      )

      if position is not None:
        detected.append(item_name)

    except pg.ImageNotFoundException:
      pass

  return detected

def record_items(battle_number, detected):
  Path("logs").mkdir(exist_ok=True)

  for item_name in detected:
    item_counts[item_name] += 1
    now = datetime.now().isoformat(timespec="seconds")

    with open(
      "logs/farming.csv",
      "a",
      encoding="utf-8-sig",
      newline=""
    ) as f:
      writer = csv.writer(f)
      writer.writerow([
        now,
        battle_number,
        item_name,
        item_counts[item_name]
      ])

    print(
      f"★{item_name}入手! "
      f"累計:{item_counts[item_name]}"
    )

def close_result(battle_number):
  """リザルト画面の処理"""

  # 連射モード
  if MODE == "rapid":
    press_sequence(RESULT_RAPID_KEYS)
    wait(1)
    return True

  # 統計モード
  # 経験値・ギル獲得画面を送る
  press_sequence(RESULT_EXP_KEYS)

  # 入手アイテム画面の有無を判定
  if wait_for_image(
    str(ITEM_RESULT_IMAGE),
    timeout=3,
    interval=0.3,
    confidence=0.9
  ):
    print("入手アイテムあり")
    # 画面表示が安定するまで待機
    wait(0.5)

    # キャプチャ保存
    save_item_result(battle_number)

    # 将来的にOCR・統計処理を追加

    # 入手アイテム画面を閉じる
    press_sequence(RESULT_ITEM_KEYS)

  else:
    print("入手アイテムなし (または未検出)")

  wait(2)
  return True

def save_item_result(battle_number):
    """入手アイテム画面を保存する"""
    save_dir = ITEM_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = save_dir / f"{timestamp}_{battle_number:04d}.png"

    screenshot = capture_window(hwnd)
    screenshot.save(filename)
    print(f"キャプチャ保存：{filename}")

# =========================
# メイン処理
# =========================
def main():
  global hwnd
  completed = 0
  start_time = time.monotonic()

  try:
    print(f"{START_WAIT}秒後に開始します")
    print(f"緊急停止: {STOP_KEY.upper()}キー")
    print(f"動作モード: {MODE}")
    wait(START_WAIT)

    hwnd = get_active_window()
    print(f"FF4ウィンドウ取得: {hwnd}")

    for i in range(1, BATTLE_COUNT + 1):
      print(f"戦闘開始: {i}/{BATTLE_COUNT}")

      use_alarm()
      battle()
      completed += 1
      if not close_result(i):
        break

      print(f"戦闘終了: {completed}回")

  except KeyboardInterrupt:
    print("手動停止しました")

  except pg.FailSafeException:
    print("緊急停止しました")

  except RuntimeError as e:
    print(f"緊急停止: {e}")

  finally:
    elapsed = time.monotonic() - start_time

    print("--------------------")
    print(f"処理完了回数: {completed}")
    print(f"経過時間: {elapsed / 60:.1f}分")
    print("--------------------")

if __name__ == "__main__":
  main()