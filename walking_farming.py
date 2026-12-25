from capture import get_active_window
import time
import pyautogui as pg
import keyboard
import argparse

# =========================
# 設定
# =========================
MOVE_SECONDS = 1.0     # 片方向への移動時間
KEY_INTERVAL = 0.05    # キー入力間隔
START_WAIT = 5         # 開始までの猶予
STOP_KEY = "f8"        # 緊急停止キー
RESULT_KEY = "enter"   # リザルト送り用キー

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

parser.add_argument(
  "-fast",
  "--fast",
  action="store_true",
  help="高速移動モード (移動キー長押し)"
)

args = parser.parse_args()

if not args.ws and not args.ad:
  parser.error("移動方向を指定してください (-ws または -ad)")

# 高速モードではPyAutoGUIの自動待機を無効化
if args.fast:
  pg.PAUSE = 0.0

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
def wait_for_focus(on_lost=None):
  check_stop()

  if get_active_window() == hwnd:
    return 0.0

  start = time.monotonic()

  # 長押し中のキーを解放
  if on_lost is not None:
    on_lost()

  print("フォーカス喪失: 一時停止")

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

# 指定方向へのキー長押し+リザルト送り
def move_fast(key):
  end_time = time.monotonic() + MOVE_SECONDS
  held = False

  # 長押し中のキーを解放
  def release_key():
    nonlocal held

    if held:
      pg.keyUp(key)

  try:
    while time.monotonic() < end_time:
      check_stop()

      # フォーカス監視
      # 喪失時は移動キーを解放して一時停止
      end_time += wait_for_focus(release_key)

      # 移動キーの長押し開始・再開
      if not held:
        pg.keyDown(key)
        held = True

      # リザルト送り用キーを連打
      pg.press(RESULT_KEY)

      # 次の入力まで待機
      time.sleep(
        min(
          KEY_INTERVAL,
          max(0.0, end_time - time.monotonic())
        )
      )

  finally:
    release_key()

# =========================
# メイン処理
# =========================

def main():
  global hwnd
  start_time = time.monotonic()

  # 移動モードの選択
  move_func = move_fast if args.fast else move

  try:
    print(f"{START_WAIT}秒後に開始します")
    print(f"移動方向: {MOVE_KEYS}")
    print(f"移動モード: {'高速' if args.fast else '通常'}")
    print(f"片方向移動時間: {MOVE_SECONDS}秒")
    print(f"緊急停止: {STOP_KEY.upper()}キー")

    if args.fast:
      print(f"リザルト送り: {RESULT_KEY}")

    time.sleep(START_WAIT)

    # アクティブウィンドウを記憶
    hwnd = get_active_window()
    print(f"ウィンドウ取得: {hwnd}")

    print("自動移動開始")

    while True:
      for key in MOVE_KEYS:
        move_func(key)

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

    if args.fast:
      pg.keyUp(RESULT_KEY)

    elapsed = time.monotonic() - start_time

    print("--------------------")
    print(f"経過時間: {elapsed / 60:.1f}分")
    print("--------------------")

if __name__ == "__main__":
  main()