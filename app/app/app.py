import os, sys, threading, time, traceback
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import tts_core

OUT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "NileVoice")
os.makedirs(OUT_DIR, exist_ok=True)
REC_PATH = os.path.join(OUT_DIR, "my_voice.wav")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("صوتي بالمصري - استنساخ الصوت")
        self.geometry("720x620")
        self.ref = REC_PATH if os.path.exists(REC_PATH) else ""
        self.last_out = ""
        self.rec_frames = None
        self.rec_stream = None

        tk.Label(self, text="اكتب النص (بالعامية المصرية)", font=("Segoe UI", 12)).pack(anchor="e", padx=12, pady=(10, 2))
        self.text = tk.Text(self, height=10, font=("Segoe UI", 14), wrap="word")
        self.text.pack(fill="both", expand=True, padx=12)
        self.text.tag_configure("rtl", justify="right")
        self.text.insert("1.0", "اهلا بيكم في دقيقة مع شيفو. النهارده هحكيلكم حكاية من التاريخ.", "rtl")

        f = ttk.LabelFrame(self, text="صوتك (الريفرنس)")
        f.pack(fill="x", padx=12, pady=8)
        self.ref_label = tk.Label(f, text=self._ref_text(), anchor="e")
        self.ref_label.pack(fill="x", padx=6, pady=4)
        row = tk.Frame(f); row.pack(pady=4)
        ttk.Button(row, text="اختار ملف صوت (wav/flac)", command=self.pick_ref).pack(side="left", padx=4)
        self.rec_btn = ttk.Button(row, text="سجّل صوتك (ابدأ)", command=self.toggle_rec)
        self.rec_btn.pack(side="left", padx=4)
        tk.Label(f, text="سجّل 20 لـ 30 ثانية كلام عادي في مكان هادي", fg="gray").pack()

        row2 = tk.Frame(self); row2.pack(pady=6)
        self.gen_btn = ttk.Button(row2, text="ولّد الصوت", command=self.generate)
        self.gen_btn.pack(side="left", padx=6)
        self.play_btn = ttk.Button(row2, text="شغّل", command=self.play, state="disabled")
        self.play_btn.pack(side="left", padx=6)
        self.save_btn = ttk.Button(row2, text="احفظ باسم...", command=self.save_as, state="disabled")
        self.save_btn.pack(side="left", padx=6)

        self.status = tk.Label(self, text="جاهز", anchor="e", fg="#06c")
        self.status.pack(fill="x", padx=12, pady=(0, 8))

    def _ref_text(self):
        return ("الصوت المختار: " + os.path.basename(self.ref)) if self.ref else "لسه ما اخترتش صوت"

    def set_status(self, s):
        self.after(0, lambda: self.status.config(text=s))

    def pick_ref(self):
        p = filedialog.askopenfilename(filetypes=[("Audio", "*.wav *.flac *.ogg")])
        if p:
            self.ref = p
            self.ref_label.config(text=self._ref_text())

    def toggle_rec(self):
        try:
            import sounddevice as sd
            import numpy as np
        except Exception as e:
            messagebox.showerror("خطأ", "التسجيل مش شغال: %s" % e); return
        if self.rec_stream is None:
            self.rec_frames = []
            def cb(indata, frames, t, status):
                self.rec_frames.append(indata.copy())
            self.rec_stream = sd.InputStream(samplerate=24000, channels=1, dtype="float32", callback=cb)
            self.rec_stream.start()
            self.rec_btn.config(text="وقّف التسجيل")
            self.set_status("بيسجّل... اتكلم عادي 20 لـ 30 ثانية")
        else:
            self.rec_stream.stop(); self.rec_stream.close(); self.rec_stream = None
            import soundfile as sf
            audio = np.concatenate(self.rec_frames) if self.rec_frames else np.zeros((1, 1), dtype="float32")
            sf.write(REC_PATH, audio, 24000)
            self.ref = REC_PATH
            self.ref_label.config(text=self._ref_text())
            self.rec_btn.config(text="سجّل صوتك (ابدأ)")
            self.set_status("اتحفظ التسجيل (%d ثانية)" % (len(audio) // 24000))

    def generate(self):
        txt = self.text.get("1.0", "end").strip()
        if not txt:
            messagebox.showinfo("", "اكتب نص الأول"); return
        if not self.ref or not os.path.exists(self.ref):
            messagebox.showinfo("", "اختار أو سجّل صوتك الأول"); return
        self.gen_btn.config(state="disabled")
        out = os.path.join(OUT_DIR, "output_%s.wav" % time.strftime("%Y%m%d_%H%M%S"))
        def work():
            try:
                tts_core.synthesize(txt, self.ref, out, log=self.set_status)
                self.last_out = out
                self.after(0, lambda: (self.play_btn.config(state="normal"), self.save_btn.config(state="normal")))
                self.set_status("خلص. الملف: " + out)
            except Exception:
                err = traceback.format_exc()
                open(os.path.join(OUT_DIR, "error.log"), "w", encoding="utf-8").write(err)
                self.set_status("حصل خطأ. الملف error.log في Documents\\NileVoice")
            finally:
                self.after(0, lambda: self.gen_btn.config(state="normal"))
        threading.Thread(target=work, daemon=True).start()

    def play(self):
        if self.last_out:
            import winsound
            winsound.PlaySound(self.last_out, winsound.SND_FILENAME | winsound.SND_ASYNC)

    def save_as(self):
        if not self.last_out:
            return
        p = filedialog.asksaveasfilename(defaultextension=".wav", filetypes=[("WAV", "*.wav")])
        if p:
            import shutil
            shutil.copyfile(self.last_out, p)
            self.set_status("اتحفظ: " + p)


if __name__ == "__main__":
    App().mainloop()
