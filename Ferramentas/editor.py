"""Editor de tradução de Kartia para Windows."""
import os, sys, traceback, subprocess, unicodedata
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

ROOT=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
LOG=ROOT/'Edicoes'/'montagem.log'
def gerar():
    import contextlib
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open('w',encoding='utf8') as arquivo,contextlib.redirect_stdout(arquivo),contextlib.redirect_stderr(arquivo):
        try:
            import montar
            montar.build()
            import verificar
            return 0
        except Exception:
            traceback.print_exc()
            return 1

def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))

class Editor:
    def __init__(self,root,p):
        self.root=root
        self.p=p
        self.current=None
        self.proc=None
        self.job=None
        self.page=0
        self.lock=False
        root.title('Kartia  •  Editor de tradução PT-BR')
        root.geometry('1160x715')
        root.minsize(915,610)
        root.configure(bg='#eef2f6')
        style=ttk.Style()
        style.theme_use('clam')
        style.configure('.',font=('Segoe UI',10))
        style.configure('TFrame',background='#eef2f6')
        style.configure('TLabel',background='#eef2f6',foreground='#183044')
        style.configure('TButton',padding=(10,6),background='#dde6ef',borderwidth=0)
        style.map('TButton',background=[('active','#c9d8e3')])
        style.configure('A.TButton',background='#096e68',foreground='white')
        style.map('A.TButton',background=[('active','#08534e'),('disabled','#7a959a')])
        style.configure('Treeview',rowheight=29,background='white',fieldbackground='white',foreground='#233c50',borderwidth=0)
        style.map('Treeview',background=[('selected','#155777')],foreground=[('selected','white')])
        style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),padding=5)
        bar=tk.Frame(root,bg='#142c41',padx=18,pady=12)
        bar.pack(fill='x')
        tk.Label(bar,text='KARTIA',font=('Georgia',19,'bold'),fg='#f3d59d',bg='#142c41').pack(side='left')
        tk.Label(bar,text='   /   Editor de tradução    •    PT-BR',font=('Segoe UI',11),fg='white',bg='#142c41').pack(side='left')
        self.buildbtn=ttk.Button(bar,text='Gerar jogo e patch',style='A.TButton',command=self.build)
        self.buildbtn.pack(side='right')
        ttk.Button(bar,text='Salvar projeto',command=self.save).pack(side='right',padx=8)
        top=ttk.Frame(root,padding=(16,12))
        top.pack(fill='x')
        self.sec=tk.StringVar(value='Tudo')
        self.q=tk.StringVar()
        self.filter=tk.StringVar(value='Todas as linhas')
        secs=['Tudo']+list(dict.fromkeys(x.sec for x in p.rows))
        ttk.Combobox(top,textvariable=self.sec,values=secs,state='readonly',width=15).pack(side='left')
        ttk.Label(top,text='   Buscar  ').pack(side='left')
        self.search=ttk.Entry(top,textvariable=self.q)
        self.search.pack(side='left',expand=True,fill='x',ipady=3)
        ttk.Button(top,text='Limpar',command=lambda:self.q.set('')).pack(side='left',padx=7)
        ttk.Combobox(top,textvariable=self.filter,state='readonly',width=20,values=['Todas as linhas','Modificadas','Iguais ao inglês','Conferir largura']).pack(side='right')
        self.info=tk.StringVar(value='Pronto')
        self.count=tk.StringVar()
        foot=ttk.Frame(root,padding=(16,10))
        foot.pack(side='bottom',fill='x')
        ttk.Label(foot,textvariable=self.info).pack(side='left')
        ttk.Button(foot,text='Pasta do jogo',command=lambda:os.startfile(ROOT/'Edicoes')).pack(side='right')
        ttk.Button(foot,text='Ajuda',command=lambda:os.startfile(ROOT/'LEIA-ME.txt')).pack(side='right',padx=5)
        mid=ttk.Panedwindow(root,orient='horizontal')
        mid.pack(fill='both',expand=True,padx=16)
        left=ttk.Frame(mid)
        right=ttk.Frame(mid,padding=(14,0,0,0))
        mid.add(left,weight=6);mid.add(right,weight=5)
        pager=ttk.Frame(left,padding=(0,9,0,0));pager.pack(fill='x',side='bottom')
        ttk.Button(pager,text='‹',width=3,command=lambda:self.turn(-1)).pack(side='left')
        ttk.Button(pager,text='›',width=3,command=lambda:self.turn(1)).pack(side='left',padx=4)
        ttk.Label(pager,textvariable=self.count).pack(side='left')
        self.tree=ttk.Treeview(left,show='headings',columns=('sec','id','pt'),selectmode='browse')
        for k,t,w in [('sec','Seção',92),('id','Bloco / linha',133),('pt','Português',320)]:
            self.tree.heading(k,text=t,anchor='w')
            self.tree.column(k,width=w,stretch=k=='pt',minwidth=50)
        y=ttk.Scrollbar(left,command=self.tree.yview)
        y.pack(fill='y',side='right')
        self.tree.configure(yscrollcommand=y.set)
        self.tree.pack(fill='both',expand=True)
        self.tree.tag_configure('par',background='#f4f8fb')
        self.tree.tag_configure('edit',foreground='#00786a')
        self.tree.bind('<<TreeviewSelect>>',self.selected)
        self.caption=tk.StringVar()
        ttk.Label(right,textvariable=self.caption,font=('Segoe UI',12,'bold')).pack(anchor='w',pady=4)
        ttk.Label(right,text='Texto de referência (em Vídeos, título padrão em português)').pack(anchor='w',pady=(9,4))
        self.en=tk.Text(right,height=3,width=30,wrap='word',font=('Segoe UI',11),bg='#dee7ef',relief='flat',padx=10,pady=8)
        self.en.pack(fill='x')
        ttk.Label(right,text='Português brasileiro').pack(anchor='w',pady=(12,4))
        self.val=tk.StringVar()
        self.field=ttk.Entry(right,textvariable=self.val,font=('Segoe UI',12))
        self.field.pack(fill='x',ipady=6)
        self.hint=ttk.Label(right,wraplength=375)
        self.hint.pack(fill='x',pady=(6,8))
        row=ttk.Frame(right);row.pack(fill='x')
        ttk.Button(row,text='Desfazer',command=self.undo).pack(side='left')
        ttk.Button(row,text='Reverter linha',command=self.revert).pack(side='left',padx=5)
        ttk.Button(row,text='Aplicar ↵',style='A.TButton',command=self.apply).pack(side='right')
        ttk.Label(right,text='Contexto da tradução',font=('Segoe UI',10,'bold')).pack(anchor='w',pady=(16,5))
        self.preview=tk.Text(right,width=30,height=6,font=('Georgia',11),wrap='word',padx=13,pady=12,relief='flat',bg='#142c41',fg='#e0ecf5',spacing3=5)
        self.preview.tag_configure('atual',foreground='#ffdc90')
        self.preview.pack(fill='both',expand=True)
        self.val.trace_add('write',self.meter)
        self.field.bind('<Return>',lambda e:self.apply())
        root.bind('<Control-s>',lambda e:self.save())
        root.bind('<Control-f>',lambda e:self.search.focus_set())
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.index=[normal(x.en+' '+x.grupo+' '+x.pt) for x in p.rows]
        for var in (self.sec,self.q,self.filter):var.trace_add('write',self.delay)
        self.refresh()

    def delay(self,*args):
        if self.job:self.root.after_cancel(self.job)
        self.job=self.root.after(250,self.refresh)

    def refresh(self):
        self.job=None
        if not self.pending():return
        term=normal(self.q.get())
        sec=self.sec.get();f=self.filter.get()
        self.matches=[i for i,x in enumerate(self.p.rows) if (sec=='Tudo' or x.sec==sec) and term in self.index[i]
          and (f!='Modificadas' or i in self.p.dirty)
          and (f!='Iguais ao inglês' or x.en==x.pt and x.pt.strip())
          and (f!='Conferir largura' or 'conferir' in self.p.largura(i,x.pt))]
        self.page=0
        self.render()

    def turn(self,d):
        if self.pending() and 0<=(self.page+d)*300<len(self.matches):
            self.page+=d
            self.render()

    def vals(self,i):
        x=self.p.rows[i]
        return (x.sec,x.grupo+' / '+x.numero,('* ' if i in self.p.dirty else '')+x.pt)

    def render(self):
        self.tree.delete(*self.tree.get_children())
        self.current=None
        a=self.page*300
        for j,i in enumerate(self.matches[a:a+300]):
            self.tree.insert('','end',iid=str(i),values=self.vals(i),tags=('edit' if i in self.p.dirty else 'par' if j%2==0 else '',))
        n=len(self.matches)
        self.count.set(f'{a+1 if n else 0}–{min(n,a+300)} de {n} linhas')
        self.field.config(state='normal' if n else 'disabled')
        if n:self.tree.selection_set(str(self.matches[a]))
        else:
            self.caption.set('Sem resultados');self.val.set('');self.hint.config(text='')
            for box in [self.en,self.preview]:
                box.config(state='normal');box.delete('1.0','end');box.config(state='disabled')

    def pending(self):
        if self.current is None or self.p.rows[self.current].pt==self.val.get():return True
        return self.apply()

    def selected(self,event=None):
        sel=self.tree.selection()
        if not sel or int(sel[0])==self.current:return
        if not self.pending():
            self.tree.selection_set(str(self.current));return
        i=int(sel[0]);self.current=i;x=self.p.rows[i]
        self.caption.set(f'{x.sec}   /   {x.grupo}   ·   {x.numero}')
        self.en.config(state='normal');self.en.delete('1.0','end')
        self.en.insert('end',x.en);self.en.config(state='disabled')
        self.val.set(x.pt)

    def meter(self,*args):
        i=self.current
        if i is None:return
        s=self.val.get()
        try:
            self.hint.config(text=self.p.avaliar(i,s)+'    '+self.p.largura(i,s),foreground='#12645c')
        except Exception as err:self.hint.config(text=str(err),foreground='#aa342b')
        self.preview.config(state='normal');self.preview.delete('1.0','end')
        for j in range(max(0,i-2),min(i+3,len(self.p.rows))):
            x=self.p.rows[j]
            if x.grupo==self.p.rows[i].grupo:
                self.preview.insert('end',(s if j==i else x.pt)+'\n','atual' if i==j else '')
        if self.p.rows[i].sec=='Vídeos':
            from PIL import ImageTk
            from titulos import desenhar
            try:
                self.amostra=ImageTk.PhotoImage(desenhar(s,self.p.rows[i].key%18==17))
                self.preview.delete('1.0','end')
                self.preview.image_create('1.0',image=self.amostra)
            except ValueError:pass
        self.preview.config(state='disabled')

    def update(self,i):
        x=self.p.rows[i]
        self.index[i]=normal(x.en+' '+x.grupo+' '+x.pt)
        if self.tree.exists(str(i)):self.tree.item(str(i),values=self.vals(i))
        self.info.set(f'{len(self.p.dirty)} alterações por salvar')
        self.meter()

    def apply(self):
        i=self.current
        if i is None:return True
        try:
            self.p.aplicar(i,self.val.get());self.update(i);return True
        except Exception as err:messagebox.showerror('Confira a linha',str(err));return False

    def revert(self):
        if self.current is not None:
            self.val.set(self.p.rows[self.current].pt)
            self.val.set(self.p.base[self.current])
            if not self.apply():self.val.set(self.p.rows[self.current].pt)

    def undo(self):
        if self.current is not None and self.val.get()!=self.p.rows[self.current].pt:
            self.val.set(self.p.rows[self.current].pt);return
        if self.p.history:
            i,s=self.p.history.pop()
            self.p.aplicar(i,s,False)
            if i==self.current:self.val.set(s)
            self.update(i)

    def save(self):
        if self.proc:return False
        if not self.apply():return False
        try:
            pasta=self.p.salvar()
            if pasta:
                for k in self.tree.get_children():self.tree.item(k,values=self.vals(int(k)))
            self.info.set('Projeto salvo. Cópia em Backups.' if pasta else 'Projeto em dia.')
            return True
        except Exception as err:messagebox.showerror('Erro ao salvar',str(err));return False

    def build(self):
        if self.proc or not self.save():return
        cmd=[sys.executable]+([] if getattr(sys,'frozen',False) else [__file__])+['--gerar']
        try:self.proc=subprocess.Popen(cmd,cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW)
        except Exception as e:messagebox.showerror('Falha ao iniciar',str(e));return
        self.buildbtn.config(state='disabled')
        self.info.set('Gerando BIN, CUE e PPF. Aguarde a verificação…')
        self.root.after(500,self.check)

    def check(self):
        if self.proc.poll() is None:self.root.after(500,self.check);return
        ok=self.proc.returncode==0
        self.proc=None;self.buildbtn.config(state='normal')
        self.info.set('Montagem verificada.' if ok else 'Erro na montagem.')
        if ok:messagebox.showinfo('Tudo pronto','Abra Edicoes/Kartia-PTBR.cue no emulador.\nPatch salvo em Patches.')
        else:messagebox.showerror('Montagem interrompida',LOG.read_text('utf8')[-750:] if LOG.exists() else 'Verifique a pasta do projeto.')

    def close(self):
        if self.proc:messagebox.showinfo('Aguarde','A geração do jogo ainda está em andamento.');return
        if self.p.dirty or (self.current is not None and self.val.get()!=self.p.rows[self.current].pt):
            choice=messagebox.askyesnocancel('Fechar','Salvar as mudanças antes de sair?')
            if choice is None or choice and not self.save():return
        self.root.destroy()

if __name__=='__main__':
    if '--gerar' in sys.argv:sys.exit(gerar())
    root=tk.Tk();root.withdraw()
    try:
        from projeto import Projeto
        app=Editor(root,Projeto())
        if '--teste' in sys.argv:
            root.update()
            assert app.current==0
            app.sec.set('Magias');app.refresh();root.update()
            assert len(app.matches)==100
            app.val.set('Teste');assert app.apply()
            app.undo();assert not app.p.dirty
            app.sec.set('Vídeos');app.refresh();root.update()
            assert len(app.matches)==36
            app.val.set('A última missão');assert app.apply()
            app.undo();assert not app.p.dirty
            root.destroy()
        else:
            root.deiconify();root.mainloop()
    except Exception as e:
        if '--teste' in sys.argv:raise
        messagebox.showerror('Não foi possível abrir Kartia','Confira a pasta Textos e a imagem americana original em ROM.\n\n'+str(e))
        sys.exit(1)
