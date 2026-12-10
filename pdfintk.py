import tkinter as tk
import pymupdf  # ancien nom d'import : fitz

#Quasi straight from l'IA

class PdfViewer(tk.Frame):
    def __init__(self, master, pdf_path, zoom=1.0):
        super().__init__(master)
        self.doc = pymupdf.open(pdf_path)
        self.page_index = 0
        self.zoom = zoom
        self.photo = None

        self.canvas = tk.Canvas(self, bg="gray50", cursor="pencil")
        self.vbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.hbar = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.vbar.set,
                              xscrollcommand=self.hbar.set)

        self.vbar.pack(side="right", fill="y")
        self.hbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="bottom", fill="both", expand=True)

        toolbar = tk.Frame(self)
        toolbar.pack(side="top", fill="x")
        tk.Button(toolbar, text="◀ page", command=self.prev_page).pack(side="left")
        tk.Button(toolbar, text="page ▶", command=self.next_page).pack(side="left")
        tk.Button(toolbar, text="Zoom −",
                  command=lambda: self.set_zoom(self.zoom / 1.25)).pack(side="left")
        tk.Button(toolbar, text="Zoom +",
                  command=lambda: self.set_zoom(self.zoom * 1.25)).pack(side="left")
        tk.Button(toolbar, text="Effacer traits", command=self.clear_lines).pack(side="left")
        self.page_label = tk.Label(toolbar, text="")
        self.page_label.pack(side="left", padx=10)

        # --- pan : clic molette (bouton 2) pour déplacer la vue ---
        self.canvas.bind("<ButtonPress-2>", self.on_pan_press)
        self.canvas.bind("<B2-Motion>", self.on_pan_drag)
        self.canvas.bind("<ButtonRelease-2>", self.on_pan_release)
        self.panning = False

        self.canvas.bind_all("<MouseWheel>", self.on_wheel)   # Windows / macOS
        self.canvas.bind_all("<Button-4>", self.on_wheel)     # Linux
        self.canvas.bind_all("<Button-5>", self.on_wheel)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.line_id = None
        self.points = []
        self.annotations = {}   # {n° de page: [[(x, y), ...], ...]  (tracés libres)}

        self.show_page()

    # ---------------------------------------------------------------- affichage
    def show_page(self):
        page = self.doc[self.page_index]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(self.zoom, self.zoom), alpha=False)
        self.photo = tk.PhotoImage(data=pix.tobytes("ppm"))

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
        self.canvas.configure(scrollregion=(0, 0, pix.width, pix.height))

        for points in self.annotations.get(self.page_index, []):
            coords = []
            for x, y in points:
                coords.extend([x * pix.width, y * pix.height])
            self.canvas.create_line(*coords, fill="red", width=2,
                                    smooth=True, tags="annot")
        self.page_label.configure(
            text=f"Page {self.page_index + 1}/{len(self.doc)}  (zoom {self.zoom:.0%})")

    # ------------------------------------------------------------------ molette
    def on_wheel(self, event):
        if event.num == 4 or getattr(event, "delta", 0) > 0:
            step = -1
        elif event.num == 5 or getattr(event, "delta", 0) < 0:
            step = 1
        else:
            return
        if event.state & 0x0004:        # Ctrl -> zoom
            self.set_zoom(self.zoom * (1.25 if step < 0 else 1 / 1.25))
        elif event.state & 0x0001:      # Shift -> horizontal
            self.canvas.xview_scroll(step * 3, "units")
        else:
            self.canvas.yview_scroll(step * 3, "units")

     # ---------------------------------------------------------------------- pan
    def on_pan_press(self, event):
        self.canvas.scan_mark(event.x, event.y)   # mémorise le point de départ
        self.panning = True
        self.canvas.configure(cursor="fleur")     # curseur "déplacement"

    def on_pan_drag(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)  # déplace la vue

    def on_pan_release(self, event):
        self.panning = False
        self.canvas.configure(cursor="pencil")

    # -------------------------------------------------------------------- zoom
    def set_zoom(self, zoom):
        self.zoom = max(0.2, min(8.0, zoom))
        self.show_page()

    # -------------------------------------------------------------------- pages
    def next_page(self):
        if self.page_index < len(self.doc) - 1:
            self.page_index += 1
            self.show_page()

    def prev_page(self):
        if self.page_index > 0:
            self.page_index -= 1
            self.show_page()

    # ------------------------------------------------------------------- dessin
    def on_press(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        self.points = [(x, y)]                       # début du tracé libre
        self.line_id = self.canvas.create_line(
            x, y, x, y, fill="red", width=2, smooth=True, tags="annot")

    def on_drag(self, event):
        if self.line_id is None:
            return
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        px, py = self.points[-1]
        if abs(x - px) < 2 and abs(y - py) < 2:      # évite les micro-points
            return
        self.points.append((x, y))
        coords = [c for p in self.points for c in p] # on redessine tout le tracé
        self.canvas.coords(self.line_id, *coords)

    def on_release(self, event):
        if self.line_id is None:
            return
        if len(self.points) < 2:                     # simple clic sans mouvement
            self.canvas.delete(self.line_id)
            self.line_id = None
            return
        w, h = self.photo.width(), self.photo.height()
        self.annotations.setdefault(self.page_index, []).append(
            [(x / w, y / h) for (x, y) in self.points])
        self.line_id = None

    def clear_lines(self):
        self.annotations.pop(self.page_index, None)
        self.show_page()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Lecteur PDF")
    PdfViewer(root, "C:\Info\Correcop\essai pdf in tkinter\exemple.pdf").pack(fill="both", expand=True)
    root.geometry("900x1000")
    root.mainloop()