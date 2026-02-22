import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import asyncio
import socket
import threading
from datetime import datetime
import io

# Importações para geração de documentos PDF e Gráficos estatísticos
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import matplotlib.pyplot as plt

class NetworkPortScanner:
    def __init__(self, root):
        self.root = root
        self.root.title("NetworkPortScanner v0.7")
        self.root.minsize(350, 450) # Tamanho mínimo para manter a usabilidade
        self.root.geometry("520x600")
        
        # --- Configuração de Identidade Visual (Dark Mode) ---
        self.bg_principal = "#1e2124"
        self.bg_secundario = "#2f3136"
        self.texto_branco = "#ffffff"
        self.verde_sucesso = "#43b581"
        self.azul_destaque = "#7289da"

        self.root.configure(bg=self.bg_principal)
        
        # Grid responsivo: a linha da tabela (2) e a coluna (0) expandem com a janela
        self.root.grid_rowconfigure(2, weight=1) 
        self.root.grid_columnconfigure(0, weight=1)
        
        # Variáveis de estado do escaneamento
        self.portas_escaneadas = 0
        self.portas_abertas = 0
        self.total_tasks = 0
        
        self.configurar_estilos()
        self.montar_interface()

    def configurar_estilos(self):
        """ Configura a aparência dos componentes do Tkinter (Scrollbars, Tabelas, etc) """
        estilo = ttk.Style()
        estilo.theme_use('clam')
        estilo.configure("Treeview", background=self.bg_secundario, foreground=self.texto_branco, 
                         fieldbackground=self.bg_secundario, borderwidth=0, font=("Consolas", 10))
        estilo.configure("Treeview.Heading", background=self.bg_principal, foreground=self.texto_branco, borderwidth=0)
        estilo.map("Treeview", background=[('selected', self.azul_destaque)])
        estilo.configure("TProgressbar", thickness=15, background=self.azul_destaque)

    def montar_interface(self):
        """ Cria os elementos visuais da aplicação """
        # Frame superior para entradas de dados
        frame_config = tk.LabelFrame(self.root, text=" Painel de Controlo ", bg=self.bg_principal, 
                                     fg=self.texto_branco, padx=10, pady=10, font=("Arial", 10, "bold"))
        frame_config.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
        for i in range(4): frame_config.grid_columnconfigure(i, weight=1)

        # Campos de Alvo (IP) e Velocidade
        tk.Label(frame_config, text="Alvo:", bg=self.bg_principal, fg=self.texto_branco).grid(row=0, column=0, sticky="w")
        self.entrada_ip = tk.Entry(frame_config, bg=self.bg_secundario, fg=self.texto_branco, insertbackground="white", borderwidth=0)
        self.entrada_ip.insert(0, "127.0.0.1")
        self.entrada_ip.grid(row=0, column=1, padx=10, sticky="ew")

        tk.Label(frame_config, text="Velocidade:", bg=self.bg_principal, fg=self.texto_branco).grid(row=0, column=2, padx=10)
        self.combo_velocidade = ttk.Combobox(frame_config, values=["Lento", "Equilibrado", "Turbo"], state="readonly")
        self.combo_velocidade.set("Turbo")
        self.combo_velocidade.grid(row=0, column=3, sticky="ew")

        # Campos de Portas e Protocolo
        tk.Label(frame_config, text="Portas:", bg=self.bg_principal, fg=self.texto_branco).grid(row=1, column=0, sticky="w", pady=10)
        self.entrada_portas = tk.Entry(frame_config, bg=self.bg_secundario, fg=self.texto_branco, insertbackground="white", borderwidth=0)
        self.entrada_portas.insert(0, "1-65535")
        self.entrada_portas.grid(row=1, column=1, padx=10, sticky="ew")

        tk.Label(frame_config, text="Protocolo:", bg=self.bg_principal, fg=self.texto_branco).grid(row=1, column=2, padx=20)
        self.combo_proto = ttk.Combobox(frame_config, values=["TCP", "UDP", "AMBOS"], state="readonly")
        self.combo_proto.set("TCP")
        self.combo_proto.grid(row=1, column=3, sticky="ew")

        # Área de Botões de ação
        frame_botoes = tk.Frame(self.root, bg=self.bg_principal)
        frame_botoes.grid(row=1, column=0, pady=5)

        self.btn_iniciar = tk.Button(frame_botoes, text="▶ INICIAR VARREDURA", command=self.iniciar_thread_scan, 
                                   bg=self.verde_sucesso, fg="white", font=("Arial", 10, "bold"), width=20)
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)

        self.btn_salvar_pdf = tk.Button(frame_botoes, text="📄 GERAR RELATÓRIO PDF", command=self.salvar_pdf, 
                                  state=tk.DISABLED, bg=self.azul_destaque, fg="white", font=("Arial", 10, "bold"), width=25)
        self.btn_salvar_pdf.pack(side=tk.LEFT, padx=5)

        # Tabela (Treeview) para exibir resultados em tempo real
        container_tabela = tk.Frame(self.root, bg=self.bg_principal)
        container_tabela.grid(row=2, column=0, padx=20, sticky="nsew")
        
        colunas = ("Porta", "Protocolo", "Status", "Serviço")
        self.tabela = ttk.Treeview(container_tabela, columns=colunas, show='headings')
        
        self.tabela.heading("Porta", text="PORTA")
        self.tabela.column("Porta", anchor="center", width=80)
        self.tabela.heading("Protocolo", text="PROTOCOLO")
        self.tabela.column("Protocolo", anchor="center", width=60)
        self.tabela.heading("Status", text="STATUS")
        self.tabela.column("Status", anchor="center", width=60)
        self.tabela.heading("Serviço", text="SERVIÇO")
        self.tabela.column("Serviço", anchor="center", width=150)
        
        scrollbar = ttk.Scrollbar(container_tabela, orient=tk.VERTICAL, command=self.tabela.yview)
        self.tabela.configure(yscroll=scrollbar.set)
        self.tabela.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Barra de rodapé com Status e Progresso
        frame_footer = tk.Frame(self.root, bg=self.bg_principal)
        frame_footer.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.lbl_status = tk.Label(frame_footer, text="PRONTO PARA SCAN", bg=self.bg_principal, fg=self.azul_destaque, font=("Consolas", 10, "bold"))
        self.lbl_status.pack()

        self.barra_progresso = ttk.Progressbar(frame_footer, orient=tk.HORIZONTAL, mode='determinate')
        self.barra_progresso.pack(fill="x", pady=10)

        tk.Label(frame_footer, text="© 2026 Francis Nascimento.", bg=self.bg_principal, fg="#555555", font=("Arial", 9, "bold")).pack()

    async def scan_porta(self, ip, port, proto, semaforo, timeout):
        """ Função assíncrona que tenta conectar a uma porta específica """
        async with semaforo: # Garante que não ultrapassaremos o limite de conexões simultâneas
            try:
                if proto == "TCP":
                    # Tentativa de handshake TCP
                    conn = asyncio.open_connection(ip, port)
                    _, writer = await asyncio.wait_for(conn, timeout=timeout)
                    writer.close()
                    await writer.wait_closed()
                else: # Protocolo UDP (Connectionless)
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    sock.settimeout(timeout)
                    sock.sendto(b'', (ip, port))
                    sock.recvfrom(1024) # Se receber resposta, a porta está aberta
                    sock.close()
                
                # Se chegou aqui sem erro, a porta está aberta
                self.portas_abertas += 1
                try: serv = socket.getservbyport(port, proto.lower())
                except: serv = "desconhecido"
                
                # Atualiza a tabela na thread principal do Tkinter
                self.root.after(0, lambda: self.tabela.insert("", 0, values=(port, proto, "ABERTA ✅", serv)))
            except:
                pass # Timeout ou Erro significa porta fechada/filtrada
            finally:
                self.portas_escaneadas += 1
                self.root.after(0, self.atualizar_ui)

    def atualizar_ui(self):
        """ Atualiza a barra de progresso e o texto de status """
        if self.total_tasks > 0:
            perc = (self.portas_escaneadas / self.total_tasks) * 100
            self.barra_progresso['value'] = perc
            self.lbl_status.config(text=f"A PROCESSAR: {self.portas_escaneadas}/{self.total_tasks} | ABERTAS: {self.portas_abertas}")

    def iniciar_thread_scan(self):
        """ Prepara os dados e inicia o loop de eventos assíncronos em uma Thread separada """
        alvo = self.entrada_ip.get().strip()
        lista = self.processar_portas()
        
        if not alvo or not lista:
            messagebox.showwarning("Aviso", "Verifique o alvo e o formato das portas!")
            return

        # Reseta interface para o novo scan
        self.tabela.delete(*self.tabela.get_children())
        self.btn_iniciar.config(state=tk.DISABLED)
        self.btn_salvar_pdf.config(state=tk.DISABLED)
        self.portas_escaneadas = 0
        self.portas_abertas = 0
        
        def run_async():
            """ Worker da Thread: cria um novo loop assíncrono para as tarefas de rede """
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Configurações de performance baseadas na escolha do usuário
            configs = {
                "Lento": (200, 2.5),       # Poucas conexões, tempo alto (preciso)
                "Equilibrado": (300, 1.5), # Equilíbrio para redes domésticas
                "Turbo": (500, 0.8)       # Alta agressividade e velocidade
            }
            v_semaforo, v_timeout = configs[self.combo_velocidade.get()]
            
            semaforo = asyncio.Semaphore(v_semaforo)
            tarefas = []
            proto = self.combo_proto.get()
            
            # Gera a lista de tarefas a serem executadas
            for p in lista:
                if proto in ["TCP", "AMBOS"]: 
                    tarefas.append(self.scan_porta(alvo, p, "TCP", semaforo, v_timeout))
                if proto in ["UDP", "AMBOS"]: 
                    tarefas.append(self.scan_porta(alvo, p, "UDP", semaforo, v_timeout))
            
            self.total_tasks = len(tarefas)
            
            # Executa todas as tarefas simultaneamente
            loop.run_until_complete(asyncio.gather(*tarefas))
            loop.close()
            self.root.after(0, self.finalizar)
            
        # Inicia a thread para não travar a interface gráfica (GUI)
        threading.Thread(target=run_async, daemon=True).start()

    def processar_portas(self):
        """ Transforma o texto de entrada (ex: 1-100 ou 80,443) em uma lista de inteiros """
        entrada = self.entrada_portas.get().replace(" ", "")
        try:
            if "-" in entrada:
                inicio, fim = map(int, entrada.split("-"))
                return list(range(max(1, inicio), min(65536, fim + 1)))
            return [int(p) for p in entrada.split(",") if 0 < int(p) < 65536]
        except: return None

    def finalizar(self):
        """ Reabilita os botões e avisa o usuário do término """
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_salvar_pdf.config(state=tk.NORMAL)
        self.lbl_status.config(text=f"CONCLUÍDO - ENCONTRADAS: {self.portas_abertas}")
        messagebox.showinfo("Concluído", f"Varredura Finalizada!\nTotal: {self.portas_abertas} portas abertas.")

    def salvar_pdf(self):
        """ Gera um relatório PDF profissional com gráfico estatístico """
        alvo = self.entrada_ip.get()
        arquivo = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"Relatorio_{alvo}.pdf")
        if not arquivo: return

        try:
            # Coleta dados da tabela para o relatório
            tcps = udps = 0
            dados_tabela = [["PORTA", "PROTOCOLO", "STATUS", "SERVIÇO"]]
            for item in self.tabela.get_children():
                valores = self.tabela.item(item)['values']
                dados_tabela.append(valores)
                if valores[1] == "TCP": tcps += 1
                else: udps += 1

            # --- Geração do Gráfico Matplotlib em Memória ---
            buf = io.BytesIO()
            plt.figure(figsize=(5, 4))
            labels = [f'TCP ({tcps})', f'UDP ({udps})']
            sizes = [tcps, udps]
            if tcps == 0 and udps == 0: sizes, labels = [1, 0], ['Nenhuma Aberta', '']
            
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', colors=['#7289da', '#43b581'], startangle=140)
            plt.title(f"Distribuição de Portas Abertas em {alvo}")
            plt.savefig(buf, format='png', bbox_inches='tight')
            buf.seek(0)
            plt.close()

            # --- Construção do Documento PDF ---
            doc = SimpleDocTemplate(arquivo, pagesize=A4)
            elementos = []
            estilos = getSampleStyleSheet()

            elementos.append(Paragraph(f"<b>RELATÓRIO DE VARREDURA DE REDE</b>", estilos['Title']))
            elementos.append(Spacer(1, 10))
            elementos.append(Paragraph(f"<b>Desenvolvido por:</b> Francis Nascimento", estilos['Normal']))
            elementos.append(Paragraph(f"<b>Alvo:</b> {alvo} | <b>Data:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilos['Normal']))
            elementos.append(Spacer(1, 20))

            # Adiciona o gráfico gerado
            img = Image(buf, width=300, height=240)
            elementos.append(img)
            elementos.append(Spacer(1, 20))

            # Estilização da tabela no PDF
            t = Table(dados_tabela, colWidths=[80, 80, 100, 150])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#7289da")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#f9f9f9")),
            ]))
            elementos.append(t)

            doc.build(elementos)
            messagebox.showinfo("Sucesso", "PDF profissional gerado com gráfico!")
        except Exception as e:
            messagebox.showerror("Erro no PDF", f"Erro crítico: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkPortScanner(root)
    root.mainloop()