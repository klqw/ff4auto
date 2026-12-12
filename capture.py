
import ctypes
from ctypes import wintypes
import time
import sys
from pathlib import Path

user32 = ctypes.windll.user32

# DPIスケーリング対策
user32.SetProcessDPIAware()

from PIL import ImageGrab

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"

# Windows APIの型設定
user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetClientRect.argtypes = [
  wintypes.HWND,
  ctypes.POINTER(wintypes.RECT)
]

user32.ClientToScreen.argtypes = [
  wintypes.HWND,
  ctypes.POINTER(wintypes.POINT)
]


def get_active_window():
  """アクティブウィンドウを取得"""
  hwnd = user32.GetForegroundWindow()

  if not hwnd:
    raise RuntimeError("ウィンドウ取得失敗")

  return hwnd


def capture_window(hwnd):
  """ウィンドウのクライアント領域を取得"""

  rect = wintypes.RECT()

  if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
    raise RuntimeError("ウィンドウサイズ取得失敗")

  width = rect.right - rect.left
  height = rect.bottom - rect.top

  point = wintypes.POINT(0, 0)

  if not user32.ClientToScreen(hwnd, ctypes.byref(point)):
    raise RuntimeError("ウィンドウ座標取得失敗")

  left = point.x
  top = point.y

  return ImageGrab.grab(
    bbox=(left, top, left + width, top + height),
    all_screens=True
  )


def main():
  IMAGE_DIR.mkdir(parents=True, exist_ok=True)

  name = sys.argv[1] if len(sys.argv) > 1 else "window"

  print("5秒後にアクティブウィンドウをキャプチャします")
  time.sleep(5)

  hwnd = get_active_window()
  screenshot = capture_window(hwnd)

  filename = IMAGE_DIR / f"{name}.png"
  screenshot.save(filename)

  print(f"キャプチャサイズ: {screenshot.size}")
  print(f"保存完了: {filename}")


if __name__ == "__main__":
  main()
