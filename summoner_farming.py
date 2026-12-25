from capture import get_active_window, capture_window
import keyboard
import cv2
import time
import pyautogui as pg
import numpy as np

THRESHOLD = 0.85      # マッチング精度
KEY_INTERVAL = 0.15   # ボタン入力間隔
STOP_KEY = "f8"       # 緊急停止キー

# 検証用画像の読み込み (グレースケール)
summoner_img = cv2.imread("templates/summoner.png", cv2.IMREAD_GRAYSCALE)
hell_flapper_img = cv2.imread("templates/hellflapper.png", cv2.IMREAD_GRAYSCALE)
arachne_img = cv2.imread("templates/arachne.png", cv2.IMREAD_GRAYSCALE)
goblin_img = cv2.imread("templates/goblin.png", cv2.IMREAD_GRAYSCALE)
thunder_dragon_img = cv2.imread("templates/thunder_dragon.png", cv2.IMREAD_GRAYSCALE)

# 敵名テンプレートの切り出し
summoner_template = summoner_img[568:598, 294:370]
hell_flapper_template = hell_flapper_img[568:598, 294:453]
arachne_template = arachne_img[568:598, 294:453]
goblin_template = goblin_img[568:598, 294:453]
thunder_dragon_template = thunder_dragon_img[568:598, 294:453]

# 敵名辞書化
MONSTER_TEMPLATES = {
  "hell_flapper": hell_flapper_template,
  "arachne": arachne_template,
  "goblin": goblin_template,
  "thunder_dragon": thunder_dragon_template
}

# 緊急停止処理
def check_stop():
  if keyboard.is_pressed(STOP_KEY):
    raise KeyboardInterrupt

# フォーカス監視処理
def wait_for_focus(hwnd):
  check_stop()

  if get_active_window() == hwnd:
    return

  print("フォーカス喪失: 一時停止")

  while get_active_window() != hwnd:
    check_stop()
    time.sleep(0.1)

  print("フォーカス復帰: 再開")

# テンプレートとの一致度を取得
def match_name(region, template):
  result = cv2.matchTemplate(
    region,
    template,
    cv2.TM_CCOEFF_NORMED
  )

  _, max_val, _, max_loc = cv2.minMaxLoc(result)

  return max_val

# 敵一覧の判定
def detect_enemy_list(image):
  first_row = image[563:600, 290:570]
  second_row = image[592:632, 290:570]

  # 1行目が召喚士なら待機状態
  if match_name(first_row, summoner_template) >= THRESHOLD:
    return "summoner_only"

  # 2行目に召喚士がいなければ判定対象外
  if match_name(second_row, summoner_template) < THRESHOLD:
    return "unknown"

  # 1行目の召喚モンスターを判定
  for name, template in MONSTER_TEMPLATES.items():
    if match_name(first_row, template) >= THRESHOLD:
      return name

  return "unknown"

# 画像キャプチャ関数
def capture_screen(hwnd):
  screenshot = capture_window(hwnd)

  return np.array(screenshot.convert("L"))

# 攻撃関数
def attack_target(hwnd):
  """召喚されたモンスターを攻撃"""
  for key in ("enter", "w", "enter"):
    check_stop()

    if get_active_window() != hwnd:
      raise RuntimeError("攻撃入力中にフォーカス喪失")

    pg.press(key)
    time.sleep(KEY_INTERVAL)


# 動作
def main():
  print("5秒後に画像認識を開始します")
  time.sleep(5)

  hwnd = get_active_window()
  previous_state = None
  attacked = False
  kill_count = 0

  while True:
    check_stop()
    wait_for_focus(hwnd)

    # ゲーム画面の取得
    image = capture_screen(hwnd)

    # フォーカス監視
    if get_active_window() != hwnd:
      time.sleep(0.1)
      continue

    # 敵一覧の判定取得
    state = detect_enemy_list(image)

    if state != previous_state:
      print(state)
      previous_state = state

    # 召喚士のみ
    if state == "summoner_only":
      if attacked:
        kill_count += 1
        print(f"撃破数: {kill_count}")

      attacked = False

    # ヘルフラッパー / アルケニー / ゴブリン / 雷竜 召喚時
    elif state in MONSTER_TEMPLATES and not attacked:
      attack_target(hwnd)
      attacked = True

    time.sleep(0.1)


if __name__ == "__main__":
  try:
    main()
  except KeyboardInterrupt:
    print("スクリプトを終了しました")
  except RuntimeError as e:
    print(f"異常終了: {e}")