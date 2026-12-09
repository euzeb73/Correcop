import tkinter as tk

root = tk.Tk()
root.title("root en grille + frames indépendants")
root.geometry("500x300")

# Permet aux lignes/colonnes de root de s'adapter au redimensionnement
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)
root.rowconfigure(1, weight=1)

frame_grille_1 = tk.Frame(root, bg="#e3f2fd", padx=10, pady=10)
frame_grille_2 = tk.Frame(root, bg="#e8f5e9", padx=10, pady=10)
frame_pack_3 = tk.Frame(root, bg="#fff3e0", padx=10, pady=10)

# Tous les enfants directs de root utilisent .grid()
frame_grille_1.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
frame_grille_2.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
frame_pack_3.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=6, pady=6)

# 1er frame : sa propre grille (lignes/colonnes propres à frame_grille_1)
tk.Label(frame_grille_1, text="Nom :", bg="#e3f2fd").grid(row=0, column=0, sticky="w")
tk.Entry(frame_grille_1).grid(row=0, column=1, padx=5)

# 2e frame : sa propre grille
tk.Button(frame_grille_2, text="A1").grid(row=0, column=0, padx=4, pady=4)
tk.Button(frame_grille_2, text="A2").grid(row=0, column=1, padx=4, pady=4)

# 3e frame : .pack() à l'intérieur alors que le frame lui-même est en .grid() dans root
tk.Label(frame_pack_3, text="Zone de messages (.pack)", bg="#fff3e0").pack(anchor="w")
tk.Button(frame_pack_3, text="Valider").pack(side="right", padx=5, pady=5)

root.mainloop()