from capture import get_active_window
import time
import pyautogui as pg
import keyboard

# =========================
# 設定
# =========================

# 移動方向
MOVE_KEYS = ["w", "s"]  # 上下移動
# MOVE_KEYS = ["a", "d"]  # 左右移動

MOVE_SECONDS = 1.0    # 片方向への移動時間
KEY_INTERVAL = 0.05   # キー入力間隔
START_WAIT = 5        # 開始までの猶予
STOP_KEY = "f8"       # 緊急停止キー

pg.FAILSAFE = True

hwnd = None

# =========================
# 共通処理
# =========================

def check_stop():
  """緊急停止チェック"""

  # F8キーによる手動停止
  if keyboard.is_pressed(STOP_KEY):
    raise KeyboardInterrupt

  # ウィンドウフォーカスの確認
  if hwnd is not None:
    if get_active_window() != hwnd:
      raise RuntimeError("ゲーム画面からフォーカスが外れました")

def move(key):
  """指定方向へのキー入力を繰り返す"""
  end_time = time.monotonic() + MOVE_SECONDS

  while time.monotonic() < end_time:
    check_stop()
    pg.keyDown(key)

    try:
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