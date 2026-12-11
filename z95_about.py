import tkinter as tk
import random, math
import os, sys
import customtkinter as ctk

def abrir_janela_sobre(parent, lang="PT-BR"):
    sobre_i18n = {
        "PT-BR": ("Sobre", "VERSAO 2.0", "IDEALIZACAO, DESENVOLVIMENTO E RESPONSAVEL", "Idealizador & Responsavel: Rafael Favorito Miyahira\nContato: rfmiyahira@gmail.com\nDesenvolvimento: Criado por Rafael Favorito Miyahira com auxilio de Inteligencia Artificial (Google AI)", "HISTORICO COMPLETO DE VERSOES", "[v2.0 - ATUAL]", "FECHAR"),
        "EN":    ("About", "VERSION 2.0", "CREATOR, DEVELOPMENT & MAINTAINER", "Creator & Maintainer: Rafael Favorito Miyahira\nContact: rfmiyahira@gmail.com\nDevelopment: Created by Rafael Favorito Miyahira with Artificial Intelligence assistance (Google AI)", "COMPLETE VERSION HISTORY", "[v2.0 - CURRENT]", "CLOSE"),
        "ES":    ("Acerca de", "VERSION 2.0", "CREADOR, DESARROLLO Y MANTENEDOR", "Creador y Responsable: Rafael Favorito Miyahira\nContacto: rfmiyahira@gmail.com\nDesarrollo: Creado por Rafael Favorito Miyahira con asistencia de Inteligencia Artificial (Google AI)", "HISTORIAL COMPLETO DE VERSIONES", "[v2.0 - ACTUAL]", "CERRAR"),
        "IT":    ("Informazioni", "VERSIONE 2.0", "IDEATORE, SVILUPPO E RESPONSABILE", "Ideatore e Responsabile: Rafael Favorito Miyahira\nContatto: rfmiyahira@gmail.com\nSviluppo: Creato da Rafael Favorito Miyahira con l'ausilio dell'Intelligenza Artificiale (Google AI)", "CRONOLOGIA COMPLETA DELLE VERSIONI", "[v2.0 - ATTUALE]", "CHIUDI"),
        "DE":    ("Uber", "VERSION 2.0", "ERSTELLER, ENTWICKLUNG & BETREUER", "Ersteller & Betreuer: Rafael Favorito Miyahira\nKontakt: rfmiyahira@gmail.com\nEntwicklung: Erstellt von Rafael Favorito Miyahira mit Unterstutzung kunstlicher Intelligenz (Google AI)", "VOLLSTANDIGE VERSIONSGESCHICHTE", "[v2.0 - AKTUELL]", "SCHLIESSEN"),
        "FR":    ("A propos", "VERSION 2.0", "CREATEUR, DEVELOPPEMENT & RESPONSABLE", "Createur & Responsable : Rafael Favorito Miyahira\nContact : rfmiyahira@gmail.com\nDeveloppement : Cree par Rafael Favorito Miyahira avec l'aide de l'Intelligence Artificielle (Google AI)", "HISTORIQUE COMPLET DES VERSIONS", "[v2.0 - ACTUELLE]", "FERMER"),
        "RU":    ("O programme", "VERSIYA 2.0", "SOZDATEL, RAZRABOTKA I PODDERZHKA", "Sozdatel i avtor: Rafael Favorito Miyahira\nKontakt: rfmiyahira@gmail.com\nRazrabotka: Sozdano Rafaelem Favorito Miyahira pri podderzhke Iskusstvennogo Intellekta (Google AI)", "POLNAYA ISTORIYA VERSIY", "[v2.0 - TEKUSHCHAYA]", "ZAKRYT"),
    }
    is_pt = (lang == "PT-BR")
    s_tit, s_ver, s_aut_t, s_aut_b, s_hist, s_v104, s_btn = sobre_i18n.get(lang, sobre_i18n["EN"])
    top = ctk.CTkToplevel(parent)
    top.title(f"Z95: Expansion Kit v2.0 - {s_tit}")
    top.configure(fg_color="#0F1115")
    top.resizable(False, False)
    top.transient(parent)
    top.grab_set()

    w_win, h_win = 760, 580
    px = parent.winfo_rootx() + max(0, (parent.winfo_width() - w_win) // 2)
    py = parent.winfo_rooty() + max(0, (parent.winfo_height() - h_win) // 2)
    top.geometry(f"{w_win}x{h_win}+{px}+{py}")

    estado = {"vivo": True, "t": 0.0}
    def _fechar(event=None):
        estado["vivo"] = False
        try:
            top.grab_release()
            top.destroy()
        except Exception:
            pass
    top.protocol("WM_DELETE_WINDOW", _fechar)
    top.bind("<Escape>", _fechar)
    top.bind("<Return>", _fechar)

    hdr = tk.Canvas(top, width=w_win, height=92, bg="#14171D", highlightthickness=0, bd=0)
    hdr.pack(fill="x")
    hdr.create_rectangle(6, 6, w_win - 6, 86, fill="#191D24", outline="#566573", width=2)
    borda_ouro = hdr.create_rectangle(8, 8, w_win - 8, 84, outline="#D4AC0D", width=1)
    for rx, ry in [(16, 16), (w_win - 16, 16), (16, 76), (w_win - 16, 76)]:
        hdr.create_oval(rx - 3, ry - 3, rx + 3, ry + 3, fill="#85929E", outline="#1B2631")

    pts = [[random.uniform(20, w_win - 20), random.uniform(14, 78), random.uniform(0.4, 1.2)] for _ in range(22)]
    ovals = [hdr.create_oval(x, y, x + 3, y + 3, fill="#F4D03F", outline="") for x, y, _ in pts]
    hdr.create_text(w_win // 2 + 2, 34, text="Z95: EXPANSION KIT", font=("Bahnschrift", 21, "bold"), fill="#08090B")
    hdr.create_text(w_win // 2, 32, text="Z95: EXPANSION KIT", font=("Bahnschrift", 21, "bold"), fill="#FFD54F")
    sub_txt = f"COLLECTOR'S EDITION  |  {s_ver}"
    hdr.create_text(w_win // 2, 63, text=sub_txt, font=("Bahnschrift", 12, "bold"), fill="#82E0AA")

    def _animar():
        if not estado["vivo"]: return
        try:
            estado["t"] += 0.08
            hdr.itemconfigure(borda_ouro, outline="#FFD54F" if math.sin(estado["t"] * 2.2) > 0 else "#9A7D0A")
            for i, p_item in enumerate(pts):
                p_item[0] = 18 if p_item[0] + p_item[2] > w_win - 18 else p_item[0] + p_item[2]
                yy = p_item[1] + math.sin(estado["t"] + i) * 1.5
                hdr.coords(ovals[i], p_item[0], yy, p_item[0] + 3, yy + 3)
            top.after(45, _animar)
        except Exception: pass
    _animar()
    scroll = ctk.CTkScrollableFrame(top, width=w_win - 36, height=405, fg_color="#12151A", border_width=2, border_color="#3B424C", scrollbar_button_color="#34495E", scrollbar_button_hover_color="#D4AC0D")
    scroll.pack(padx=14, pady=(10, 8), fill="both", expand=True)

    f_sec = ctk.CTkFont(family="Bahnschrift", size=15, weight="bold")
    f_ver = ctk.CTkFont(family="Bahnschrift", size=14, weight="bold")
    f_txt = ctk.CTkFont(family="Segoe UI", size=13)
    f_bld = ctk.CTkFont(family="Segoe UI", size=13, weight="bold")

    card_aut = ctk.CTkFrame(scroll, fg_color="#1A1E26", border_width=1, border_color="#D4AC0D", corner_radius=6)
    card_aut.pack(fill="x", padx=6, pady=(4, 10))
    ctk.CTkLabel(card_aut, text=s_aut_t, font=f_sec, text_color="#F4D03F", anchor="w").pack(fill="x", padx=14, pady=(10, 4))
    corpo_aut = s_aut_b
    ctk.CTkLabel(card_aut, text=corpo_aut, font=f_bld, text_color="#EAECEE", justify="left", anchor="w").pack(fill="x", padx=14, pady=(0, 10))

    ctk.CTkLabel(scroll, text=s_hist, font=f_sec, text_color="#F5B041", anchor="w").pack(fill="x", padx=8, pady=(2, 6))

    versoes = [
        (s_v104, True,
         "\u2022 Arquitetura Dual-Engine (SDL 1.2 Classico + SDL3 v0.5.2 moderno) totalmente isolada, com controles exclusivos SDL3 (Mouse 1996, Suavizacao Y, Scanlines CRT e Resolucao Auto Widescreen), abertura no monitor ativo da Launcher e deteccao automatica de fim de partida com 6s de comemoracao\n"
         "\u2022 Seletor de Mecanica & Editor Visual de Parametros (Params) com presets prontos (Preset SDL3 Original, Preset SDL 1.2, Zod Padrao, MS-DOS 1996 e Personalizado), nomes traduzidos, descricoes detalhadas e limites seguros\n"
         "\u2022 Gerador Balanceado de Mapas Skirmish (+Mapa) com remix modular de setores reais (32x32) dos 57 mapas oficiais, espelhamento simetrico Norte/Sul, pontes calibradas, tamanhos ate 200x200, exclusao protegida (skirmish_*.map) e integracao direta com o Editor de Mapas\n"
         "\u2022 Z95 Map Editor Pro: Selecao Retangular com Copiar/Colar (Ctrl+C/Ctrl+V) e preview fantasma, Espelhamento (Inv H/V), aba Carimbos (prefabs_terrain.json), Pincel Inteligente (Auto:Estrada e Auto:Agua), Drag-Extend de padroes (1 a 10 tiles), Random Brush (Shift+Clique), Validador Tatico (Linting) e icones com tooltips\n"
         "\u2022 Novo Editor de Mapas nativo em Python (z95_map_editor.py) substituindo o editor legado em C++, com suporte completo a tiles, objetos, zonas, Undo/Redo, balde, conta-gotas, seletor de camada, selecao multipla e Copiar/Colar/Duplicar\n"
         "\u2022 Renderizacao fidedigna dos 5 planetas com montanhas em 2 camadas, pontes destrutiveis fatiadas por extensao, bandeiras e fabricas animadas\n"
         "\u2022 Novo Minimapa Tatico animado ao vivo direto no Launcher com zoom in/out tipo lupa (roda do mouse), arraste e abertura em tela cheia\n"
         "\u2022 Editor Visual Pro (z95_ui_designer.py) com suporte a Temas independentes, filtros por tipo de objeto, controle de camadas (+Z/-Z), ajuste de transparencia nos botoes, redimensionamento e maximizacao da janela\n"
         "\u2022 Novos botoes metalicos em relevo 3D, icones transparentes de Manual e UI, Arquivo de Combate interativo (Historico de Partidas, Melhores Tempos e 12 Emblemas Industriais de Patente de Sem Rank/Recruta a Warlord)\n"
         "\u2022 Novo Visualizador de Log de Batalha cronometrado com telemetria precisa de unidades construidas/perdidas, inimigos abatidos, bandeiras conquistadas e desfecho\n"
         "\u2022 Traducao completa dos audios internos do jogo (vozes dos robos, computador tatico e alertas) e de todas as cutscenes de campanha em PT-BR, com pastas de audio organizadas por idioma\n"
         "\u2022 Atualizacao e conversao das cutscenes para formato .MP4 remasterizado (640x400) com player embutido (sem ffplay externo) e otimizacao inteligente de espaco em disco\n"
         "\u2022 Codigo-fonte completo (pasta source_dev) e ferramentas visuais de criacao (Editor de Mapas, Gerador Skirmish, Editor de Parametros e UI/Scenes Designer) incluidos no instalador\n"
         "\u2022 Suporte completo a 7 idiomas (inclusao do Italiano IT), Manual original de 1996 integrado na interface, cutscenes remasterizadas (640x400) e transicoes continuas sem exibir a Area de Trabalho" if is_pt else
         "\u2022 Fully isolated Dual-Engine architecture (Classic SDL 1.2 + Modern SDL3 v0.5.2) with exclusive SDL3 controls (1996 Mouse, Y-Smoothing, CRT Scanlines, Auto Widescreen), active-monitor launch, and automatic match-end detection with 6s victory celebration\n"
         "\u2022 Mechanics Selector & Visual Parameter Editor (Params) with ready-to-use presets (Original SDL3, SDL 1.2 Z95, Zod Default, MS-DOS 1996, Custom), translated labels, full descriptions, and safe limits\n"
         "\u2022 Balanced Skirmish Map Generator (+Map) featuring 32x32 real-sector remixing from all 57 official maps, North/South symmetry, calibrated bridges, sizes up to 200x200, protected deletion (skirmish_*.map), and direct Map Editor launch\n"
         "\u2022 Z95 Map Editor Pro: Rectangular Copy/Paste (Ctrl+C/Ctrl+V) with ghost preview, Horizontal/Vertical Mirroring, Stamps tab (prefabs_terrain.json), Smart Auto-Tile Brushes (Road/Water), Pattern Drag-Extend (1-10 tiles), Random Brush (Shift+Click), Tactical Linter, and icon tooltips\n"
         "\u2022 New native Python Map Editor (z95_map_editor.py) replacing the legacy C++ editor, with full tile, object, zone editing, Undo/Redo, flood fill, eyedropper, layer lock, multi-selection, and Copy/Paste/Duplicate\n"
         "\u2022 Authentic 5-planet rendering with 2-layer extruded mountains, span-sliced destructible bridges, and animated flags/factories\n"
         "\u2022 Live animated Tactical Minimap embedded in the Launcher with mouse-wheel magnifier zoom in/out, drag pan, and full-screen tactical view\n"
         "\u2022 Visual UI Designer Pro (z95_ui_designer.py) featuring independent Themes, object type filters, layer ordering (+Z/-Z), button transparency controls, and window resize/maximize support\n"
         "\u2022 New 3D beveled metallic buttons, transparent Manual & UI icons, interactive Combat Archive (Match History, Best Times, and 12 Industrial Rank Emblems from Unranked/Recruit to Warlord)\n"
         "\u2022 New chronological Battle Log viewer with accurate telemetry for units built/lost, enemies destroyed, flags captured, and match outcome\n"
         "\u2022 Full translation/dubbing of in-game tactical audio (robot voices, tactical computer, and battle alerts) plus all campaign cutscenes in PT-BR, with modular per-language audio folders\n"
         "\u2022 Converted and remastered all cutscenes into .MP4 (640x400) with built-in playback (no external ffplay) and smart disk-space optimization\n"
         "\u2022 Full Python source code (source_dev folder) and visual creation suite (Map Editor, Skirmish Generator, Parameter Editor, and UI/Scenes Designer) bundled in the installer\n"
         "\u2022 Full 7-language support (added Italian IT), original 1996 Game Manual integrated into the UI, remastered cutscenes (640x400), and seamless dark transitions without desktop flashing"),
        ("[v1.0.3]", False,
         "• Suporte multi-monitor inteligente: deteccao em tempo real da tela ativa com indicador visual na UI\n• Seletor de monitor integrado nas resolucoes (Auto, Monitor 1, Monitor 2...: 1024x768, 800x600 e 640x480)\n• Integracao com sdl12-compat (SDL2) no Zod Engine para tela cheia moderna sem alterar resolucao do Windows\n• Correcao definitiva das cutscenes de vitoria/derrota, botao Assistir Video e desbloqueio imediato da proxima fase\n• Traducao completa dos controles de monitor/resolucao nos 6 idiomas (PT-BR, EN, ES, DE, RU, FR)\n• Nova tela Sobre estilizada no padrao Collector's Edition com animacao e leitura ampliada\n• Codigo-fonte completo e editores visuais (pasta source_dev) liberados no instalador para a comunidade" if is_pt else
         "• Smart multi-monitor support: real-time active screen detection with live display indicator on UI\n• Integrated display selector inside resolution menu (Auto, Display 1, Display 2...: 1024x768, 800x600 & 640x480)\n• sdl12-compat (SDL2) integration for Zod Engine enabling modern borderless fullscreen without desktop shifts\n• Fixed victory/defeat cutscene playback, Watch Video button, and instant next-stage unlock in Campaign\n• Full 6-language translation (PT-BR, EN, ES, DE, RU, FR) for all display indicators and resolution options\n• Redesigned Collector's Edition About screen with animated header and larger typography\n• Full source code & visual layout editors (source_dev folder) included in the installer for the community"),
        ("[v1.0.2]", False,
         "• Novo Visual Collector's Edition (1080x720) com botoes transparentes e efeito hover dourado\n• Dicas dinamicas (INFO) no rodape traduzidas nos 6 idiomas (PT-BR, EN, ES, DE, RU, FR)\n• Dublagem original das vozes dos robos e computador tatico em PT-BR + suporte aberto para novos idiomas\n• Telas estilizadas pos-batalha (Vitoria, Derrota e Recuo Tatico) com enquadramento individual\n• Correcao do video de transicao do 4o mapa em PT-BR (chegada ao Planeta Vulcanico)" if is_pt else
         "• New Collector's Edition UI (1080x720) with transparent metallic buttons and golden hover highlights\n• Dynamic footer tooltips (INFO) translated across all 6 languages (PT-BR, EN, ES, DE, RU, FR)\n• Original PT-BR robot & tactical computer voice pack + open multi-language voice folder support\n• Stylized post-battle scenes (Victory, Defeat & Tactical Retreat) with independent layouts\n• Fixed Stage 4 victory transition video in PT-BR (arriving at Volcanic Planet)"),
        ("[v1.0.1]", False,
         "• Telas animadas pos-batalha com particulas e Relatorio de Combate completo\n• Sistema de 10 patentes militares com insignias de capacete (Warlord a Soldado)\n• Player de cutscenes .MP4 embutido via SDL/OpenCV (remocao do ffplay.exe externo)\n• Transicao continua entre videos e fases sem exibir a Area de Trabalho" if is_pt else
         "• Animated post-battle scenes with particles and full Combat Report\n• 10 military rank helmet badges (Warlord down to Soldier)\n• Built-in .MP4 cutscene player via SDL/OpenCV (removed external ffplay.exe)\n• Seamless dark transitions between cutscenes and stages without desktop flashing"),
        ("[v1.0.0 - LANCAMENTO INICIAL]" if is_pt else "[v1.0.0 - INITIAL RELEASE]", False,
         "• Launcher visual moderno integrado ao motor Zod Engine (Z95)\n• Campanha completa de 20 missoes + mapas extras, Modo Livre e salvamento de recordes\n• Suporte a partidas Solo contra IA e Multiplayer LAN/IP (Host e Join) com comandos de chat\n• Suporte a 6 idiomas (PT-BR, EN, ES, DE, RU, FR) e integracao com o Editor de Mapas" if is_pt else
         "• Modern visual launcher integrated with Zod Engine (Z95)\n• Full 20-mission campaign + bonus maps, Free Mode, and best-time record tracking\n• Solo vs AI and LAN/IP Multiplayer (Host & Join) with admin chat commands\n• 6-language interface (PT-BR, EN, ES, DE, RU, FR) and Z95 Map Editor integration"),
    ]

    for v_tit, dest, v_corpo in versoes:
        card = ctk.CTkFrame(scroll, fg_color="#1D222B" if dest else "#171A20", border_width=2 if dest else 1, border_color="#F4D03F" if dest else "#343B46", corner_radius=6)
        card.pack(fill="x", padx=6, pady=5)
        ctk.CTkLabel(card, text=v_tit, font=f_ver, text_color="#FFD54F" if dest else "#85C1E9", anchor="w").pack(fill="x", padx=14, pady=(8, 2))
        ctk.CTkLabel(card, text=v_corpo, font=f_txt, text_color="#EAEDED", justify="left", anchor="w", wraplength=675).pack(fill="x", padx=14, pady=(0, 10))

    rod = ctk.CTkFrame(top, fg_color="#14171D", height=54, corner_radius=0)
    rod.pack(fill="x", side="bottom")
    ctk.CTkButton(rod, text=s_btn, width=180, height=36, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"), fg_color="#232832", hover_color="#9A7D0A", text_color="#FFD54F", border_width=2, border_color="#D4AC0D", command=_fechar).pack(pady=9)
    top.focus_force()

def abrir_janela_comandos_chat(parent, lang="PT-BR"):
    dados = {
        "PT-BR": ("COMANDOS DE CHAT NA PARTIDA", "APERTE ENTER NO JOGO E DIGITE:", "FECHAR", [
            ("/changespeed 1.5", "Altera a velocidade do jogo (ex: 0.5 a 3.0)"),
            ("/resetgame", "Reinicia imediatamente a partida atual"),
            ("/listmaps", "Lista todos os mapas disponiveis no servidor"),
            ("/changemap 2", "Troca para o mapa de numero 2 da lista"),
            ("/changeteam blue", "Muda a cor da sua equipe (red, blue, green, yellow)"),
            ("/playerinfo", "Mostra os jogadores conectados e o ping"),
        ]),
        "ES": ("COMANDOS DE CHAT EN PARTIDA", "PRESIONE ENTER EN EL JUEGO Y ESCRIBA:", "CERRAR", [
            ("/changespeed 1.5", "Cambia la velocidad del juego (ej: 0.5 a 3.0)"),
            ("/resetgame", "Reinicia inmediatamente la partida actual"),
            ("/listmaps", "Lista todos los mapas disponibles en el servidor"),
            ("/changemap 2", "Cambia al mapa numero 2 de la lista"),
            ("/changeteam blue", "Cambia el color de tu equipo (red, blue, green, yellow)"),
            ("/playerinfo", "Muestra los jugadores conectados y el ping"),
        ]),
        "EN": ("IN-GAME CHAT COMMANDS", "PRESS ENTER DURING MATCH AND TYPE:", "CLOSE", [
            ("/changespeed 1.5", "Changes game speed (e.g. 0.5 to 3.0)"),
            ("/resetgame", "Immediately restarts the current match"),
            ("/listmaps", "Lists all available maps on the server"),
            ("/changemap 2", "Switches to map number 2 in the list"),
            ("/changeteam blue", "Changes your team color (red, blue, green, yellow)"),
            ("/playerinfo", "Shows connected players and latency ping"),
        ]),
        "IT": ("COMANDI CHAT IN PARTITA", "PREMI INVIO IN GIOCO E DIGITA:", "CHIUDI", [
            ("/changespeed 1.5", "Modifica la velocita di gioco (es: 0.5 a 3.0)"),
            ("/resetgame", "Riavvia immediatamente la partita corrente"),
            ("/listmaps", "Elenca tutte le mappe disponibili sul server"),
            ("/changemap 2", "Passa alla mappa numero 2 della lista"),
            ("/changeteam blue", "Cambia il colore della tua squadra (red, blue, green, yellow)"),
            ("/playerinfo", "Mostra i giocatori connessi e il ping"),
        ]),
        "DE": ("CHAT-BEFEHLE IM SPIEL", "IM SPIEL ENTER DRUCKEN UND EINGEBEN:", "SCHLIESSEN", [
            ("/changespeed 1.5", "Andert die Spielgeschwindigkeit (z.B. 0.5 bis 3.0)"),
            ("/resetgame", "Startet das aktuelle Match sofort neu"),
            ("/listmaps", "Listet alle verfugbaren Karten auf dem Server auf"),
            ("/changemap 2", "Wechselt zu Karte Nummer 2 der Liste"),
            ("/changeteam blue", "Andert die Teamfarbe (red, blue, green, yellow)"),
            ("/playerinfo", "Zeigt verbundene Spieler und Ping an"),
        ]),
        "FR": ("COMMANDES DE CHAT EN PARTIE", "APPUYEZ SUR ENTREE EN JEU ET TAPEZ :", "FERMER", [
            ("/changespeed 1.5", "Modifie la vitesse du jeu (ex: 0.5 a 3.0)"),
            ("/resetgame", "Redemarre immediatement la partie en cours"),
            ("/listmaps", "Liste toutes les cartes disponibles sur le serveur"),
            ("/changemap 2", "Passe a la carte numero 2 de la liste"),
            ("/changeteam blue", "Change la couleur de votre equipe (red, blue, green, yellow)"),
            ("/playerinfo", "Affiche les joueurs connectes et le ping"),
        ]),
        "RU": ("KOMANDY CHATA V IGRE", "NAZHMITE ENTER V IGRE I VVEDITE:", "ZAKRYT", [
            ("/changespeed 1.5", "Izmenyaet skorost igry (napr. 0.5 - 3.0)"),
            ("/resetgame", "Nemedlenno perezapuskaet tekushchiy match"),
            ("/listmaps", "Spisok vsekh dostupnykh kart na servere"),
            ("/changemap 2", "Perekluchaet na kartu nomer 2 v spiske"),
            ("/changeteam blue", "Menyaet tsvet komandy (red, blue, green, yellow)"),
            ("/playerinfo", "Pokazyvaet podklyuchennykh igrokov i ping"),
        ]),
    }
    tit, sub, btn_txt, cmds = dados.get(lang, dados["EN"])
    top = ctk.CTkToplevel(parent)
    top.title(f"Z95 - {tit}")
    top.configure(fg_color="#0F1115")
    top.resizable(False, False)
    top.transient(parent)
    top.grab_set()

    w_win, h_win = 640, 440
    px = parent.winfo_rootx() + max(0, (parent.winfo_width() - w_win) // 2)
    py = parent.winfo_rooty() + max(0, (parent.winfo_height() - h_win) // 2)
    top.geometry(f"{w_win}x{h_win}+{px}+{py}")

    estado = {"vivo": True, "t": 0.0}
    def _fechar(event=None):
        estado["vivo"] = False
        try:
            top.grab_release()
            top.destroy()
        except Exception:
            pass
    top.protocol("WM_DELETE_WINDOW", _fechar)
    top.bind("<Escape>", _fechar)
    top.bind("<Return>", _fechar)

    hdr = tk.Canvas(top, width=w_win, height=84, bg="#14171D", highlightthickness=0, bd=0)
    hdr.pack(fill="x")
    hdr.create_rectangle(6, 6, w_win - 6, 78, fill="#191D24", outline="#566573", width=2)
    borda_ouro = hdr.create_rectangle(8, 8, w_win - 8, 76, outline="#D4AC0D", width=1)
    for rx, ry in [(16, 16), (w_win - 16, 16), (16, 68), (w_win - 16, 68)]:
        hdr.create_oval(rx - 3, ry - 3, rx + 3, ry + 3, fill="#85929E", outline="#1B2631")

    pts = [[random.uniform(20, w_win - 20), random.uniform(14, 70), random.uniform(0.4, 1.2)] for _ in range(18)]
    ovals = [hdr.create_oval(x, y, x + 3, y + 3, fill="#F4D03F", outline="") for x, y, _ in pts]
    hdr.create_text(w_win // 2 + 2, 32, text=tit, font=("Bahnschrift", 17, "bold"), fill="#08090B")
    hdr.create_text(w_win // 2, 30, text=tit, font=("Bahnschrift", 17, "bold"), fill="#F4D03F")
    hdr.create_text(w_win // 2, 57, text=sub, font=("Bahnschrift", 10, "bold"), fill="#82E0AA")

    def _animar():
        if not estado["vivo"]:
            return
        try:
            estado["t"] += 0.08
            cor_b = "#F4D03F" if math.sin(estado["t"]) > 0 else "#9A7D0A"
            hdr.itemconfigure(borda_ouro, outline=cor_b)
            for idx, (x, y, v) in enumerate(pts):
                y -= v
                if y < 12:
                    y = 72
                    x = random.uniform(20, w_win - 20)
                pts[idx][0], pts[idx][1] = x, y
                hdr.coords(ovals[idx], x, y, x + 3, y + 3)
            top.after(45, _animar)
        except Exception:
            pass
    _animar()

    box = ctk.CTkFrame(top, fg_color="#161A20", border_width=1, border_color="#D4AC0D", corner_radius=8)
    box.pack(fill="both", expand=True, padx=14, pady=(10, 8))

    for cmd_txt, desc_txt in cmds:
        row = ctk.CTkFrame(box, fg_color="#1C2129", corner_radius=6, height=38)
        row.pack(fill="x", padx=10, pady=4)
        row.pack_propagate(False)
        ctk.CTkLabel(row, text=cmd_txt, width=175, anchor="w", font=("Consolas", 12, "bold"), text_color="#F4D03F").pack(side="left", padx=(12, 6))
        ctk.CTkLabel(row, text=desc_txt, anchor="w", font=("Bahnschrift", 11), text_color="#EAECEE").pack(side="left", fill="x", expand=True, padx=(0, 10))

    ctk.CTkButton(top, text=btn_txt, width=140, height=32, font=("Bahnschrift", 12, "bold"),
                  fg_color="#1C2026", text_color="#F4D03F", border_width=1, border_color="#D4AC0D",
                  hover_color="#9A7D0A", command=_fechar).pack(pady=(2, 12))
