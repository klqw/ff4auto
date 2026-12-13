from capture import get_active_window
import time
import pyautogui as pg
import keyboard
import argparse

# =========================
# 設定
# =========================
MOVE_SECONDS = 1.0    # 片方向への移動時間
KEY_INTERVAL = 0.05   # キー入力間隔
START_WAIT = 5        # 開始までの猶予
STOP_KEY = "f8"       # 緊急停止キー

pg.FAILSAFE = True
hwnd = None

# 引数設定
parser = argparse.ArgumentParser(
  description="FF4PR 自動歩行狩りツール"
)

group = parser.add_mutually_exclusive_group()
group.add_argument(
  "-ws",
  action="store_true",
  help="上下移動"
)
group.add_argument(
  "-ad",
  action="store_true",
  help="左右移動"
)

args = parser.parse_args()

if not args.ws and not args.ad:
  parser.error("移動方向を指定してください (-ws または -ad)")

# 移動方向
MOVE_KEYS = ["w", "s"] if args.ws else ["a", "d"]

# =========================
# 共通処理
# =========================

# 緊急停止チェック
def check_stop():
  # F8キーによる手動停止
  if keyboard.is_pressed(STOP_KEY):
    raise KeyboardInterrupt

# ウィンドウフォーカス喪失時の一時停止処理
def wait_for_focus():
  check_stop()

  if get_active_window() == hwnd:
    return 0.0

  print("フォーカス喪失: 一時停止")
  start = time.monotonic()

  while get_active_window() != hwnd:
    check_stop()
    time.sleep(0.1)

  check_stop()
  print("フォーカス復帰: 再開")

  return time.monotonic() - start

# 指定方向へのキー入力を繰り返す
def move(key):
  end_time = time.monotonic() + MOVE_SECONDS

  while time.monotonic() < end_time:
    check_stop()

    # 一時停止時間だけ終了時刻を延長
    end_time += wait_for_focus()

    try:
      pg.keyDown(key)
      time.sleep(0.08)
    finally:
      pg.keyUp(key)

    time.sleep(KEY_INTERVAL)

# =========================
# メイン処理
# =========================

def main():
  global hwnd
  start_time = time.monotonic()

  try:
    print(f"{START_WAIT}秒後に開始します")
    print(f"移動方向: {MOVE_KEYS}")
    print(f"緊急停止: {STOP_KEY.upper()}キー")

    time.sleep(START_WAIT)

    # アクティブウィンドウを記憶
    hwnd = get_active_window()
    print(f"ウィンドウ取得: {hwnd}")

    print("自動移動開始")

    while True:
      for key in MOVE_KEYS:
        move(key)

  except KeyboardInterrupt:
    print("手動停止しました")

  except pg.FailSafeException:
    print("緊急停止しました")

  except RuntimeError as e:
    print(f"緊急停止: {e}")

  finally:
    # 停止時に移動キーを確実に解放
    pg.FAILSAFE = False

    for key in MOVE_KEYS:
      pg.keyUp(key)

    elapsed = time.monotonic() - start_time

    print("--------------------")
    print(f"経過時間: {elapsed / 60:.1f}分")
    print("--------------------")

if __name__ == "__main__":
  main()