import tkinter as tk
from tkinter import ttk
import ttkwidgets
import glob
from PIL import Image, ImageTk
from gif import Gif
from ds import Bareme,Copie,DS
from pdfintk import PdfViewer

class Input_grade(tk.Toplevel):
    def __init__(self, parent,ds:DS,path="C:\Info\Correcop\exemple2.pdf", eleve= 'NO name'):
        """
        Rentrer les notes du DS ds
        path est le lien vers le PDF à corriger
        """
        super().__init__(parent)
        self.parent = parent
        self.title(f'Saisie des notes pour {eleve}')
        self.eleve = eleve
        self.ds = ds
        indice = -1 #par défaut, pas trouvé
        for i, eleve in enumerate(ds.eleves):
            if eleve == self.eleve:
                indice = i
        if indice >= 0: #on a trouvé la copie de l'élève
            self.copie = ds.copies[indice]
        else:
            self.copie = Copie(ds.bareme)
        #intitulés des questions, notes et bareme
        self.questions , _= self.copie.get_question_list()
        self.notes = self.copie.get_notes()
        self.bareme = ds.bareme.get_bareme()
        #On ajoute le bonus
        self.questions.append('BONUS')
        self.notes.append('NT')
        self.bareme.append(ds.bareme.bonus)

        largeur_ecran = self.winfo_screenwidth()
        hauteur_ecran = self.winfo_screenheight()
        # Fenêtre = moitié de l'écran, ancrée en haut à gauche (0, 0)
        # self.geometry(f"{largeur_ecran // 2}x{hauteur_ecran}+0+0")
        # Fenêtre = tout l'écran, ancrée en haut à gauche (0, 0)
        self.geometry(f"{round(.95*largeur_ecran)}x{round(.95*hauteur_ecran)}+0+0")
        # self.resizable(False, False)

        #style des cadres
        bgcolor = "#8caacd"
        style = ttk.Style()
        style.configure("TFrame",background=bgcolor)
        # style.configure("TLabel",background=bgcolor)
        style.configure("TButton",background=bgcolor)
        style.configure("Horizontal.TScale",background=bgcolor)
        style.configure("Horizontal.TScale",font=("Helvetica", 12,'bold'))
        style.configure("TLabel",font=("Helvetica", 10,'bold'))

        #Cadre pour les notes à gauche
        frame_notes_main = ttk.Frame(self)

        #Hauteur en pix des gif
        size = round(3.5*hauteur_ecran/8) #350 pix pour un 800

        #L'image de fond vide pour remplacer les gifs
        im = Image.open('./img/vide.png')
        w,h = im.size
        self.empty_img = ImageTk.PhotoImage(im.convert("RGBA").resize((round(size/h*w),size)))

        #Les gifs
        self.load_gifs(size)
        self.animation = None
        self.nb_times_gif_played = 3
        # Le label qui contiendra le gif
        self.img_label = ttk.Label(frame_notes_main)
        self.img_label.configure(background=bgcolor)
        self.img_label.config(image= self.empty_img, anchor= 'center')
        
        #Clavier
        self.bind('<Key>',self.key_handler)

        # Les buttons
        # Un cadre pour les 2 premiers bouttons
        frame = ttk.Frame(frame_notes_main)
        
        self.nextq_button = ttk.Button(frame,
                text='Question suivante',
                command=self.nextq)
        
        self.prevq_button = ttk.Button(frame,
                text='Question précédente',
                command=self.prevq)
        
        self.prevq_button.pack(side= tk.LEFT,expand=True)
        self.nextq_button.pack(side= tk.LEFT,expand=True)

        # Un cadre pour numéro de la question et notes obtenues
        self.frame_notes = ttk.Frame(frame_notes_main)
        self.current_question_i = 0
        self.N_col = 11 #Doit être impair...
        self.prepare_notes()
        self.refresh_notes()

        #Le Slider de notes
        style = ttk.Style(frame_notes_main)        
        style.configure("my.Horizontal.TScale" ,sliderlength = 250)
        self.grade_button = ttkwidgets.TickScale(frame_notes_main,from_ =0, to=100,resolution=12.5,
                                                  tickinterval=12.5,style="my.Horizontal.TScale",
                                                  command = self.when_note_changed)
        self.grade_button.set(50)
        # print(self.grade_button.__getattribute__('_resolution'))
        # print(self.grade_button.get())

        # Un cadre pour les bouttons commentaires
        frame2 = ttk.Frame(frame_notes_main)
        
        self.jpp = ttk.Button(frame2,
                text='Jpp',
                command=lambda :self.animate_gif('jpp'))
        
        self.non = ttk.Button(frame2,
                text='NON !',
                command=lambda :self.animate_gif('non'))
        
        self.oui = ttk.Button(frame2,
                text='OUI !',
                command=lambda :self.animate_gif('oui'))
        
        self.jpp.pack(side= tk.LEFT,expand=True)
        self.non.pack(side= tk.LEFT,expand=True)
        self.oui.pack(side= tk.LEFT,expand=True)


        # LA grille de frame_notes_main (partie gauche)
        #bouttons
        frame_notes_main.columnconfigure(0,weight=1)
        frame.grid(column=0, row=0 ,sticky="nsew", pady=40)
        # frame.pack(expand=True,pady=40)
        # Grille de notes+nom des quesitons
        
        self.frame_notes.grid(column=0, row=1 ,sticky="nsew", pady=2)
        # self.frame_notes.pack(expand=True,fill='x', pady=2)

        #Pour le slider
        # half_width = N_col // 4
        # self.grade_button.grid(column=N_col//2-half_width, row=1 ,sticky="nsew", padx=2, pady=10,columnspan=2*half_width+1)
        
        self.grade_button.grid(column=0, row=2 , pady=10,sticky="nsew")
        # self.grade_button.pack(expand=True,fill='x', pady=10)
        
        #Les gifs
        
        self.img_label.grid(column=0, row=3 ,sticky="nsew", pady=2)
        # self.img_label.pack(expand=True,fill='x', pady=2)
        # LEs boutons des gifs

        frame2.grid(column=0, row=4 ,sticky="nsew", pady=20)
        # frame2.pack(expand=True,fill='x', pady=5)
        #Bouton fin
        fin = ttk.Button(frame_notes_main,
                        text='Fin de la saisie',
                        command=self.end)
        
        fin.grid(column=0, row=5 ,sticky="nsew", pady=20)
        # fin.pack(expand=True,fill='x', pady=5)

        #Test
        # test_frame = ttk.Frame(self)
        # test = ttk.Button(test_frame,text='TEST')
        # test.pack(expand=True,fill='both')
        # # test_frame.grid(column=1,row=0,sticky='nsew')
        # test_frame.pack(side = 'right',expand=True,fill='y')

        # self.columnconfigure(2, weight=1)
        # #Test 2
        # test_frame2 = ttk.Frame(self)
        # test2 = ttk.Button(test_frame2,text='AUTRE TEST')
        # test2.pack(expand=True,fill='both')
        # test_frame2.grid(column=1,row=0,sticky='nsew')

        frame_copie = PdfViewer(self,path)
        for i in range(2):
            self.columnconfigure(i, weight=1)
        self.rowconfigure(0,weight=1)
        

        # frame_notes_main.grid(column=0,row=0,sticky="nsew")
        frame_copie.pack(side= 'right',expand=True,fill='both')
        
        frame_notes_main.pack(side = 'left',expand=False, fill='y')


        
        # taille dispo dans la fenetre
        # self.update_idletasks()
        # ww = self.winfo_width()    # largeur intérieure en pixels
        # wh = self.winfo_height()
                
        # frame_copie.config(width=ww//2,height=wh)
        # frame_notes_main.config(width=ww//2,height=wh)
        
        

    def prepare_notes(self):
        """
        PRépare les labels pour les notes et noms des questions
        """
        N_col=self.N_col
        self.quest_labels : list[ttk.Label] = []
        self.pts_labels : list[ttk.Label] = []
        for i in range(N_col):
            lbbg = "#cff5ff"
            self.frame_notes.columnconfigure(i, weight=1)
            quest = ttk.Label(self.frame_notes, text="questions[i]", anchor="center",
                            relief="groove", padding=5,background=lbbg)
            quest.grid(row=0, column=i, sticky="nsew", padx=2, pady=2)
            self.quest_labels.append(quest)
            pts = ttk.Label(self.frame_notes, text="notes[i]", anchor="center",
                            relief="groove", padding=5,background=lbbg)
            pts.grid(row=1, column=i, sticky="nsew", padx=2, pady=2)
            self.pts_labels.append(pts)
            bgcolor = "#66f8d8"
            if i == N_col //2: # Pour celle du milieu:
                quest.configure(background=bgcolor,borderwidth=3, relief="raised")
                pts.configure(background=bgcolor,borderwidth=3, relief="raised")
        

    def refresh_notes(self):
        """
        Mets à jour les questions et les notes.
        les sauvegarde dans un fichier temp
        """
        N_col=self.N_col
        start = self.current_question_i-(N_col-1)//2 #Pas grave si c'est négatif
        stop = (self.current_question_i+(N_col-1)//2)
        if stop < len(self.questions):
            to_show=list(range(start,stop+1))
        else:
            to_show = list(range(start,len(self.questions))) #Jusqu'au bout de la liste
            to_add = stop - len(self.questions) + 1 #on ajoute les questions du début
            to_show += list(range(to_add))
        notes = []
        for i in to_show:
            if self.notes[i] == 'NT':
                notes.append(self.notes[i])
            else:
                notes.append(f'{round(self.notes[i],2)}/{self.bareme[i]}')
        questions = [f'{self.questions[i]}' for i in to_show]
        for i in range(N_col):
            qlabel = self.quest_labels[i]
            qlabel.config(text=questions[i])
            ptslabel = self.pts_labels[i]
            ptslabel.config(text=notes[i])

        self.copie.add_notes(self.notes[:-1],self.notes[-1])
        self.copie.save_notes('./tmp/copie.tmp')
        # print(self.grid_size())
        # print(self.grid_bbox())

    def when_note_changed(self,event):
        """
        Qaund on bouge le slider, on recalcule la note et on met à jour la valeur de la note
        """
        pts = self.bareme[self.current_question_i]
        percent = float(self.grade_button.get())
        self.notes[self.current_question_i] = percent*pts/100 
        self.refresh_notes()   
    
    # def adjust_grade_button(self,min,max,step):
    #     self.grade_button.__setattr__('_start',min)

    def load_gifs(self,size=220):
        self.gifs_dic ={}
        list = glob.glob('./gifs/*.gif')
        for file in list:
            self.gifs_dic[file[7:-4]]=Gif(file,size)
        print(self.gifs_dic)
        self.current_gif = self.empty_img

    def animate_gif(self,gif_name):
        if self.current_gif == gif_name:
            gif = self.gifs_dic[gif_name]
            if gif.nb_played < self.nb_times_gif_played:
                self.img_label.config(image= gif.current_frame)
                gif.next_frame()
                self.animation = self.after(75,self.animate_gif,gif_name)
            else:
                self.after_cancel(self.animation)
                gif.reset()
                self.img_label.config(image= self.empty_img)
        else:
            if self.animation is not None:
                self.after_cancel(self.animation)
            self.current_gif = gif_name
            self.animate_gif(gif_name)

    def non_traite(self):
        """
        Mets la question courante en NT et passe à la suivante
        """
        self.notes[self.current_question_i] = 'NT'
        self.nextq()
    def next10q(self):
        for i in range(10):
            self.nextq()
    def prev10q(self):
        for i in range(10):
            self.prevq()
    def nextq(self):
        if self.current_question_i < len(self.questions)-1 :
            self.current_question_i+=1
        else:
            self.current_question_i = 0
        self.refresh_notes()
    def prevq(self):
        if self.current_question_i > 0:
            self.current_question_i-=1
        else:
            self.current_question_i = len(self.questions)-1
        self.refresh_notes()
    def key_handler(self,event):
        if event.keysym == 'Right':
            self.nextq()
        if event.keysym == 'Left':
            self.prevq()
        if event.keysym == 'Next': #Page up
            self.next10q()
        if event.keysym == 'Prior': #PAge Down TODO: passer à SHIFT left et right mais pas géré nativement en tkinter apparement
            self.prev10q()
        if event.keysym == 'n' or event.keysym == 'N' :
            self.animate_gif('non')
        if event.keysym == 'o' or event.keysym == 'O' :
            self.animate_gif('oui')
        if event.keysym == 'j' or event.keysym == 'J' :
            self.animate_gif('jpp')
        if event.keysym == 'm':
            self.non_traite()
    def end(self):
        self.ds.add_copie(self.copie,self.eleve)
        self.ds.save_to_file() #sauvegarde temporaire
        #Autorisation de sauvegarde de DS
        self.parent.save_DS_button.state(['!disabled'])
        self.destroy()