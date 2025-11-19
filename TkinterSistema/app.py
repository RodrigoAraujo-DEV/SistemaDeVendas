import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

DB_FILE = "vendas.db"

con = sqlite3.connect(DB_FILE)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS cliente (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    endereco TEXT
);

CREATE TABLE IF NOT EXISTS produto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    preco REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS pedido (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    total REAL NOT NULL,
    FOREIGN KEY (cliente_id) REFERENCES cliente(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pedido_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    preco_unitario REAL NOT NULL,
    subtotal REAL NOT NULL,
    FOREIGN KEY (pedido_id) REFERENCES pedido(id) ON DELETE CASCADE,
    FOREIGN KEY (produto_id) REFERENCES produto(id)
);
""")
con.commit()

#tkinter
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Vendas - CRUD")
        self.geometry("820x520")
        self.resizable(True, True)

        self.create_menu()
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        #frames
        self.frames = {}
        for F in (ClientesFrame, ProdutosFrame, PedidosFrame):
            frame = F(self.container, self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("ClientesFrame")

    def create_menu(self):
        menubar = tk.Menu(self)

        nav_menu = tk.Menu(menubar, tearoff=0)
        nav_menu.add_command(label="Clientes", command=lambda: self.show_frame("ClientesFrame"))
        nav_menu.add_command(label="Produtos", command=lambda: self.show_frame("ProdutosFrame"))
        nav_menu.add_command(label="Pedidos", command=lambda: self.show_frame("PedidosFrame"))
        menubar.add_cascade(label="Navegação", menu=nav_menu)

        ajuda_menu = tk.Menu(menubar, tearoff=0)
        ajuda_menu.add_command(label="Sobre", command=self.mostrar_ajuda)
        menubar.add_cascade(label="Ajuda", menu=ajuda_menu)

        self.config(menu=menubar)

    def mostrar_ajuda(self):
        texto = (
            "Sistema de Vendas\n\n"
            "Integrantes do grupo:\n"
            "Rodrigo Araújo De Souza Santos - 2024 0816 7393\n"
            "Murilo Martins Ferreira - 2024 0900 8949\n"
            "Hian Matheus - 2024 0816 7482\n"
            "Descrição:\n"
            "Aplicação para cadastro de clientes, produtos e pedidos.\n"
            "Permite criar pedidos vinculados a clientes e produtos, incluir itens com quantidade\n"
            "e calcular o total automaticamente. Usa SQLite e interface Tkinter com Treeview."
        )
        messagebox.showinfo("Ajuda", texto)

    def show_frame(self, nome):
        frame = self.frames[nome]
        frame.refresh()
        frame.tkraise()


class ClientesFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        frm_top = tk.LabelFrame(self, text="Cadastro de Clientes")
        frm_top.pack(fill="x", padx=8, pady=8)

        tk.Label(frm_top, text="Nome:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.nome_var = tk.StringVar()
        self.ent_nome = tk.Entry(frm_top, textvariable=self.nome_var, width=40)
        self.ent_nome.grid(row=0, column=1, sticky="w")

        tk.Label(frm_top, text="Endereço:").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.end_var = tk.StringVar()
        self.ent_end = tk.Entry(frm_top, textvariable=self.end_var, width=40)
        self.ent_end.grid(row=1, column=1, sticky="w")

        btn_frame = tk.Frame(frm_top)
        btn_frame.grid(row=0, column=2, rowspan=2, padx=8, pady=4)

        tk.Button(btn_frame, text="Novo", width=10, command=self.novo).pack(pady=2)
        tk.Button(btn_frame, text="Salvar", width=10, command=self.salvar).pack(pady=2)
        tk.Button(btn_frame, text="Excluir", width=10, command=self.excluir).pack(pady=2)

        # Grade
        frm_tab = tk.LabelFrame(self, text="Clientes Cadastrados")
        frm_tab.pack(fill="both", expand=True, padx=8, pady=4)

        columns = ("id", "nome", "endereco")
        self.tree = ttk.Treeview(frm_tab, columns=columns, show="headings")
        for col, txt in zip(columns, ("ID", "Nome", "Endereço")):
            self.tree.heading(col, text=txt)
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("nome", width=260)
        self.tree.column("endereco", width=420)

        vsb = ttk.Scrollbar(frm_tab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        frm_tab.rowconfigure(0, weight=1)
        frm_tab.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.selected_id = None

    def refresh(self):
        self.atualizar_grade()

    def atualizar_grade(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        cur.execute("SELECT id, nome, endereco FROM cliente ORDER BY id DESC")
        for row in cur.fetchall():
            self.tree.insert("", tk.END, values=row)

    def novo(self):
        self.selected_id = None
        self.nome_var.set("")
        self.end_var.set("")
        self.ent_nome.focus()

    def salvar(self):
        nome = self.nome_var.get().strip()
        end = self.end_var.get().strip()
        if not nome:
            messagebox.showwarning("Atenção", "Nome é obrigatório.")
            return
        if self.selected_id is None:
            cur.execute("INSERT INTO cliente (nome, endereco) VALUES (?, ?)", (nome, end))
            con.commit()
            messagebox.showinfo("Sucesso", "Cliente cadastrado.")
        else:
            cur.execute("UPDATE cliente SET nome=?, endereco=? WHERE id=?", (nome, end, self.selected_id))
            con.commit()
            messagebox.showinfo("Sucesso", "Cliente atualizado.")
        self.novo()
        self.atualizar_grade()

    def on_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        self.selected_id = int(vals[0])
        self.nome_var.set(vals[1])
        self.end_var.set(vals[2])

    def excluir(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um cliente para excluir.")
            return
        vals = self.tree.item(sel[0], "values")
        _id, nome = int(vals[0]), vals[1]
        if messagebox.askyesno("Confirmar", f"Deseja excluir o cliente {_id} - {nome}? (pedidos relacionados serão apagados)"):
            cur.execute("DELETE FROM cliente WHERE id=?", (_id,))
            con.commit()
            messagebox.showinfo("Sucesso", "Cliente excluído.")
            self.novo()
            self.atualizar_grade()

# Frame: Produtos

class ProdutosFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        frm_top = tk.LabelFrame(self, text="Cadastro de Produtos")
        frm_top.pack(fill="x", padx=8, pady=8)

        tk.Label(frm_top, text="Nome:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.nome_var = tk.StringVar()
        self.ent_nome = tk.Entry(frm_top, textvariable=self.nome_var, width=40)
        self.ent_nome.grid(row=0, column=1, sticky="w")

        tk.Label(frm_top, text="Preço (R$):").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.preco_var = tk.StringVar()
        self.ent_preco = tk.Entry(frm_top, textvariable=self.preco_var, width=20)
        self.ent_preco.grid(row=1, column=1, sticky="w")

        btn_frame = tk.Frame(frm_top)
        btn_frame.grid(row=0, column=2, rowspan=2, padx=8, pady=4)
        tk.Button(btn_frame, text="Novo", width=10, command=self.novo).pack(pady=2)
        tk.Button(btn_frame, text="Salvar", width=10, command=self.salvar).pack(pady=2)
        tk.Button(btn_frame, text="Excluir", width=10, command=self.excluir).pack(pady=2)

        frm_tab = tk.LabelFrame(self, text="Produtos Cadastrados")
        frm_tab.pack(fill="both", expand=True, padx=8, pady=4)

        columns = ("id", "nome", "preco")
        self.tree = ttk.Treeview(frm_tab, columns=columns, show="headings")
        for col, txt in zip(columns, ("ID", "Nome", "Preço")):
            self.tree.heading(col, text=txt)
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("nome", width=360)
        self.tree.column("preco", width=120, anchor="e")

        vsb = ttk.Scrollbar(frm_tab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        frm_tab.rowconfigure(0, weight=1)
        frm_tab.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.selected_id = None

    def refresh(self):
        self.atualizar_grade()
        self.atualizar_comboboxes()

    def atualizar_grade(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        cur.execute("SELECT id, nome, preco FROM produto ORDER BY id DESC")
        for row in cur.fetchall():
            self.tree.insert("", tk.END, values=(row[0], row[1], f"{row[2]:.2f}"))

    def atualizar_comboboxes(self):
        # usado pelo módulo de pedidos para atualizar lista de produtos
        cur.execute("SELECT id, nome, preco FROM produto ORDER BY nome")
        self.produtos_cache = cur.fetchall()

    def novo(self):
        self.selected_id = None
        self.nome_var.set("")
        self.preco_var.set("")
        self.ent_nome.focus()

    def salvar(self):
        nome = self.nome_var.get().strip()
        preco_txt = self.preco_var.get().strip()
        try:
            preco = float(preco_txt.replace(",", "."))
        except:
            messagebox.showwarning("Atenção", "Preço inválido.")
            return
        if not nome:
            messagebox.showwarning("Atenção", "Nome é obrigatório.")
            return
        if self.selected_id is None:
            cur.execute("INSERT INTO produto (nome, preco) VALUES (?, ?)", (nome, preco))
            con.commit()
            messagebox.showinfo("Sucesso", "Produto cadastrado.")
        else:
            cur.execute("UPDATE produto SET nome=?, preco=? WHERE id=?", (nome, preco, self.selected_id))
            con.commit()
            messagebox.showinfo("Sucesso", "Produto atualizado.")
        self.novo()
        self.atualizar_grade()
        # atualizar produtos no frame de pedidos
        if isinstance(self.controller.frames.get("PedidosFrame"), PedidosFrame):
            self.controller.frames["PedidosFrame"].refresh_produtos()

    def on_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        self.selected_id = int(vals[0])
        self.nome_var.set(vals[1])
        self.preco_var.set(vals[2].replace(",", ".") if isinstance(vals[2], str) else str(vals[2])) 

    def excluir(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um produto para excluir.")
            return
        vals = self.tree.item(sel[0], "values")
        _id, nome = int(vals[0]), vals[1]
        if messagebox.askyesno("Confirmar", f"Deseja excluir o produto {_id} - {nome}? (itens de pedidos existentes não serão afetados)"):
            cur.execute("DELETE FROM produto WHERE id=?", (_id,))
            con.commit()
            messagebox.showinfo("Sucesso", "Produto excluído.")
            self.novo()
            self.atualizar_grade()
            if isinstance(self.controller.frames.get("PedidosFrame"), PedidosFrame):
                self.controller.frames["PedidosFrame"].refresh_produtos()


# Frame: Pedidos

class PedidosFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        frm_top = tk.LabelFrame(self, text="Criar Pedido")
        frm_top.pack(fill="x", padx=8, pady=8)

        tk.Label(frm_top, text="Cliente:").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        self.cliente_cb = ttk.Combobox(frm_top, state="readonly", width=40)
        self.cliente_cb.grid(row=0, column=1, sticky="w")

        tk.Label(frm_top, text="Produto:").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        self.produto_cb = ttk.Combobox(frm_top, state="readonly", width=40)
        self.produto_cb.grid(row=1, column=1, sticky="w")

        tk.Label(frm_top, text="Quantidade:").grid(row=1, column=2, padx=4, pady=4, sticky="w")
        self.qtd_var = tk.StringVar(value="1")
        self.ent_qtd = tk.Entry(frm_top, textvariable=self.qtd_var, width=8)
        self.ent_qtd.grid(row=1, column=3, sticky="w")

        btn_add = tk.Button(frm_top, text="Adicionar Item", command=self.adicionar_item)
        btn_add.grid(row=1, column=4, padx=8)

        # Itens do pedido (temporário até salvar)
        frm_items = tk.LabelFrame(self, text="Itens do Pedido (antes de salvar)")
        frm_items.pack(fill="both", expand=False, padx=8, pady=4)

        cols = ("produto_id", "produto_nome", "quantidade", "preco", "subtotal")
        self.tree_items = ttk.Treeview(frm_items, columns=cols, show="headings", height=6)
        for c, t in zip(cols, ("ID", "Produto", "Quantidade", "Preço Unit.", "Subtotal")):
            self.tree_items.heading(c, text=t)
        self.tree_items.column("produto_id", width=60, anchor="center")
        self.tree_items.column("produto_nome", width=360)
        self.tree_items.column("quantidade", width=80, anchor="center")
        self.tree_items.column("preco", width=100, anchor="e")
        self.tree_items.column("subtotal", width=120, anchor="e")
        self.tree_items.grid(row=0, column=0, sticky="nsew")
        frm_items.rowconfigure(0, weight=1)
        frm_items.columnconfigure(0, weight=1)

        btns_items = tk.Frame(frm_items)
        btns_items.grid(row=0, column=1, sticky="n", padx=4)
        tk.Button(btns_items, text="Remover Item", command=self.remover_item).pack(pady=6)
        tk.Button(btns_items, text="Limpar Itens", command=self.limpar_itens).pack(pady=6)

        # Total e salvar pedido
        frm_bottom = tk.Frame(self)
        frm_bottom.pack(fill="x", padx=8, pady=8)
        tk.Label(frm_bottom, text="Total R$").pack(side="left", padx=(4,2))
        self.total_var = tk.StringVar(value="0.00")
        tk.Label(frm_bottom, textvariable=self.total_var, font=("TkDefaultFont", 12, "bold")).pack(side="left")

        tk.Button(frm_bottom, text="Salvar Pedido", command=self.salvar_pedido).pack(side="right", padx=4)
        tk.Button(frm_bottom, text="Novo Pedido", command=self.novo_pedido).pack(side="right", padx=4)

        # Grade de pedidos já salvos
        frm_tab = tk.LabelFrame(self, text="Pedidos Cadastrados")
        frm_tab.pack(fill="both", expand=True, padx=8, pady=4)

        cols2 = ("id", "cliente", "data", "total")
        self.tree_pedidos = ttk.Treeview(frm_tab, columns=cols2, show="headings")
        for c, txt in zip(cols2, ("ID", "Cliente", "Data", "Total R$")):
            self.tree_pedidos.heading(c, text=txt)
        self.tree_pedidos.column("id", width=60, anchor="center")
        self.tree_pedidos.column("cliente", width=360)
        self.tree_pedidos.column("data", width=140)
        self.tree_pedidos.column("total", width=120, anchor="e")

        vsb = ttk.Scrollbar(frm_tab, orient="vertical", command=self.tree_pedidos.yview)
        self.tree_pedidos.configure(yscrollcommand=vsb.set)
        self.tree_pedidos.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        frm_tab.rowconfigure(0, weight=1)
        frm_tab.columnconfigure(0, weight=1)

        # detalhe do pedido selecionado
        frm_det = tk.LabelFrame(self, text="Itens do Pedido Selecionado")
        frm_det.pack(fill="both", expand=True, padx=8, pady=4)
        cols3 = ("produto", "quantidade", "preco", "subtotal")
        self.tree_det = ttk.Treeview(frm_det, columns=cols3, show="headings", height=6)
        for c, txt in zip(cols3, ("Produto", "Quantidade", "Preço", "Subtotal")):
            self.tree_det.heading(c, text=txt)
        self.tree_det.column("produto", width=360)
        self.tree_det.column("quantidade", width=80, anchor="center")
        self.tree_det.column("preco", width=120, anchor="e")
        self.tree_det.column("subtotal", width=120, anchor="e")

        self.tree_det.grid(row=0, column=0, sticky="nsew")
        frm_det.rowconfigure(0, weight=1)
        frm_det.columnconfigure(0, weight=1)

        self.tree_pedidos.bind("<<TreeviewSelect>>", self.on_select_pedido)

        # estado interno
        self.itens = [] 
        self.refresh()

    def refresh(self):
        self.refresh_clientes()
        self.refresh_produtos()
        self.atualizar_grade_pedidos()
        self.limpar_itens()

    def refresh_clientes(self):
        cur.execute("SELECT id, nome FROM cliente ORDER BY nome")
        clientes = cur.fetchall()
        self.clientes_cache = clientes
        display = [f"{c[0]} - {c[1]}" for c in clientes]
        self.cliente_cb['values'] = display
        if display:
            self.cliente_cb.current(0)
        else:
            self.cliente_cb.set("")

    def refresh_produtos(self):
        cur.execute("SELECT id, nome, preco FROM produto ORDER BY nome")
        produtos = cur.fetchall()
        self.produtos_cache = produtos
        display = [f"{p[0]} - {p[1]} (R$ {p[2]:.2f})" for p in produtos]
        self.produto_cb['values'] = display
        if display:
            self.produto_cb.current(0)
        else:
            self.produto_cb.set("")

    def adicionar_item(self):
        sel = self.produto_cb.get()
        if not sel:
            messagebox.showwarning("Atenção", "Selecione um produto.")
            return
        try:
            qtd = int(self.qtd_var.get())
            if qtd <= 0:
                raise ValueError
        except:
            messagebox.showwarning("Atenção", "Quantidade inválida.")
            return
        # recuperar produto por id
        prod_id = int(sel.split(" - ")[0])
        prod = next((p for p in self.produtos_cache if p[0] == prod_id), None)
        if not prod:
            messagebox.showwarning("Atenção", "Produto não encontrado.")
            return
        preco = float(prod[2])
        subtotal = preco * qtd
        # adicionar à lista de itens (se produto já existir, soma quantidade)
        existing = next((it for it in self.itens if it['produto_id'] == prod_id), None)
        if existing:
            existing['quantidade'] += qtd
            existing['subtotal'] = existing['quantidade'] * existing['preco_unitario']
        else:
            self.itens.append({
                'produto_id': prod_id,
                'produto_nome': prod[1],
                'quantidade': qtd,
                'preco_unitario': preco,
                'subtotal': subtotal
            })
        self.atualizar_itens_temp()

    def atualizar_itens_temp(self):
        for r in self.tree_items.get_children():
            self.tree_items.delete(r)
        total = 0.0
        for it in self.itens:
            total += it['subtotal']
            self.tree_items.insert("", tk.END, values=(
                it['produto_id'],
                it['produto_nome'],
                it['quantidade'],
                f"{it['preco_unitario']:.2f}",
                f"{it['subtotal']:.2f}"
            ))
        self.total_var.set(f"{total:.2f}")

    def remover_item(self):
        sel = self.tree_items.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um item para remover.")
            return
        vals = self.tree_items.item(sel[0], "values")
        prod_id = int(vals[0])
        self.itens = [it for it in self.itens if it['produto_id'] != prod_id]
        self.atualizar_itens_temp()

    def limpar_itens(self):
        self.itens = []
        for r in self.tree_items.get_children():
            self.tree_items.delete(r)
        self.total_var.set("0.00")
        self.qtd_var.set("1")

    def novo_pedido(self):
        self.limpar_itens()
        if self.cliente_cb['values']:
            self.cliente_cb.current(0)

    def salvar_pedido(self):
        cliente_sel = self.cliente_cb.get()
        if not cliente_sel:
            messagebox.showwarning("Atenção", "Selecione um cliente.")
            return
        if not self.itens:
            messagebox.showwarning("Atenção", "Adicione ao menos um item ao pedido.")
            return
        cliente_id = int(cliente_sel.split(" - ")[0])
        total = sum(it['subtotal'] for it in self.itens)
        data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # inserir pedido
        cur.execute("INSERT INTO pedido (cliente_id, data, total) VALUES (?, ?, ?)", (cliente_id, data, total))
        pedido_id = cur.lastrowid
        # inserir itens
        for it in self.itens:
            cur.execute(
                "INSERT INTO pedido_item (pedido_id, produto_id, quantidade, preco_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
                (pedido_id, it['produto_id'], it['quantidade'], it['preco_unitario'], it['subtotal'])
            )
        con.commit()
        messagebox.showinfo("Sucesso", f"Pedido {pedido_id} salvo. Total R$ {total:.2f}")
        self.limpar_itens()
        self.atualizar_grade_pedidos()

    def atualizar_grade_pedidos(self):
        for r in self.tree_pedidos.get_children():
            self.tree_pedidos.delete(r)
        cur.execute("""
            SELECT p.id, c.nome, p.data, p.total
            FROM pedido p
            JOIN cliente c ON p.cliente_id = c.id
            ORDER BY p.id DESC
        """)
        for row in cur.fetchall():
            self.tree_pedidos.insert("", tk.END, values=(row[0], row[1], row[2], f"{row[3]:.2f}"))
        # limpar detalhes
        for r in self.tree_det.get_children():
            self.tree_det.delete(r)

    def on_select_pedido(self, event=None):
        sel = self.tree_pedidos.selection()
        if not sel:
            return
        vals = self.tree_pedidos.item(sel[0], "values")
        pedido_id = int(vals[0])
        # carregar itens do pedido
        for r in self.tree_det.get_children():
            self.tree_det.delete(r)
        cur.execute("""
            SELECT pr.nome, pi.quantidade, pi.preco_unitario, pi.subtotal
            FROM pedido_item pi
            JOIN produto pr ON pi.produto_id = pr.id
            WHERE pi.pedido_id = ?
        """, (pedido_id,))
        total = 0.0
        for row in cur.fetchall():
            self.tree_det.insert("", tk.END, values=(row[0], row[1], f"{row[2]:.2f}", f"{row[3]:.2f}"))
            total += row[3]
        
        self.total_var.set(f"{total:.2f}")

if __name__ == "__main__":
    app = App()
    app.mainloop()
    con.close()
