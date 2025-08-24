import sys
import platform
import tkinter as tk
from PIL import ImageGrab
import pytesseract
import pyperclip
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ---- Torna o processo DPI-aware no Windows (corrige seleção deslocada) ----
if platform.system() == "Windows":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-monitor v2 (Win 8.1+)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()    # Fallback (Win 7/8)
        except Exception:
            pass

# Defina o caminho do Tesseract se necessário (Windows):
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

class ScreenCapture:
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-alpha", 0.25)   # leve transparência
        self.root.attributes("-topmost", True) # fica em primeiro plano

        self.start_x = self.start_y = None
        self.rect = None

        self.canvas = tk.Canvas(self.root, cursor="cross", bg="black", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        # Texto de instrução
        self.tip = self.canvas.create_text(
            20, 20, anchor="nw",
            text="Arraste para selecionar. Solte para capturar.",
            fill="white", font=("Segoe UI", 14, "bold")
        )

        self.root.mainloop()

    def on_press(self, event):
        self.start_x, self.start_y = event.x, event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline="red", width=2
        )

    def on_drag(self, event):
        # Atualiza o retângulo enquanto arrasta
        if self.rect is not None:
            self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        # Coordenadas dentro da janela do Tk (lógicas)
        x1, y1, x2, y2 = self.canvas.coords(self.rect)
        # Normaliza (esquerda<direita, topo<base)
        x1, x2 = sorted((int(x1), int(x2)))
        y1, y2 = sorted((int(y1), int(y2)))

        # Converte para coordenadas absolutas de tela
        abs_x1 = self.root.winfo_rootx() + x1
        abs_y1 = self.root.winfo_rooty() + y1
        abs_x2 = self.root.winfo_rootx() + x2
        abs_y2 = self.root.winfo_rooty() + y2

        # Fecha overlay antes de capturar
        self.root.destroy()

        # Captura a área exata da tela (em pixels)
        if abs_x2 > abs_x1 and abs_y2 > abs_y1:
            img = ImageGrab.grab(bbox=(abs_x1, abs_y1, abs_x2, abs_y2))
            # OCR (ajuste o lang conforme necessário: "por", "eng", "por+eng", etc.)
            text = pytesseract.image_to_string(img, lang="por+eng")
            pyperclip.copy(text.strip())
            print("Texto reconhecido e copiado para o clipboard:\n")
            print(text)
        else:
            print("Seleção inválida.")

if __name__ == "__main__":
    ScreenCapture()
