#!/usr/bin/env python3
"""Motor de midia da squad de conteudo.

Subcomandos (todos aceitam --params '<json>' ou --spec arquivo.json, e imprimem JSON):
  estado     o que chegou em entrada/ (fotos, referencias, links), briefing, historico - rode primeiro
  clientes   lista os clientes do estudio
  novo_cliente cria clientes/<nome> a partir de clientes/_modelo
  imagem     gera imagem por IA (Gemini ou endpoint compativel): fundos, ilustracoes, conceitos
  capturar   tira capturas de tela de um site (celular e computador) e extrai titulo/cores
  repo       le um repositorio do GitHub (ou pasta local): nome, descricao, stack, imagens
  arte       renderiza carrossel, post, story ou status a partir de um spec
  pacote     renderiza os mesmos slides em varios formatos (feed + story + status + quadrado...)
  fotos      analisa as fotos do cliente (nota, capa, onde cabe texto) e gera rascunhos de carrossel/story/reel;
             com "referencia": true analisa fotos de referencia (paleta + folha de contato)
  reel       renderiza video 9:16 (ou outro formato) com motion graphics e trilha sintetizada
  contato    gera folha de contato de um video ou de uma pasta de imagens
  historico  registra/lista o que ja foi publicado (para variar formatos e receitas)
  trilha     gera so a trilha (8 estilos) para ouvir antes do reel
  miniatura  teste de leitura: capa a 128 px na grade do perfil e slides a 390 px no feed
  ritmo      mede o movimento de um video: cortes na batida, quase-parada, amplitude, algo novo a cada 4 s
  copy       linter anti-texto-de-IA em PT-BR (specs, legendas, HTML)
  vivo       carrossel vivo: cada slide um MP4 em loop sem emenda, com a mesma musica continuando
  gemini     Gemini: musica (Lyria), voz (TTS), video de fundo (Veo), analisar (critica/decupagem com Gemini 4 Argon)

Uso: python squad/squad.py <comando> --dir clientes/<cliente> (--spec arquivo.json | --params '{...}')
Veja REFERENCIA.md para o formato de cada spec.
"""
import argparse
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sq_common import ErroSquad, emitir, erro_fatal, ler_params  # noqa: E402


def main():
    ap = argparse.ArgumentParser(prog="squad", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["estado", "clientes", "novo_cliente", "imagem", "capturar", "repo", "arte",
                                        "pacote", "fotos", "reel", "contato", "historico", "diagnostico",
                                        "trilha", "gemini", "vivo", "copy", "ritmo", "miniatura", "cinema"])
    ap.add_argument("--params", help="parametros em JSON")
    ap.add_argument("--spec", help="arquivo JSON com os parametros")
    ap.add_argument("--dir", default=".", help="pasta do projeto (padrao: atual)")
    args = ap.parse_args()
    base = os.path.abspath(args.dir)
    try:  # terminal do Windows: garante acentos na saida
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if args.spec and not os.path.exists(args.spec) and os.path.exists(os.path.join(base, args.spec)):
        args.spec = os.path.join(base, args.spec)  # spec relativo a pasta do cliente
    try:
        p = ler_params(args)
        if args.comando == "estado":
            from sq_estudio import estado
            emitir(estado(p, base))
        elif args.comando == "clientes":
            from sq_estudio import listar_clientes
            emitir(listar_clientes(p, base))
        elif args.comando == "novo_cliente":
            from sq_estudio import novo_cliente
            emitir(novo_cliente(p, base))
        elif args.comando == "imagem":
            from sq_imagem import gerar
            emitir(gerar(p, base))
        elif args.comando == "capturar":
            from sq_captura import capturar
            emitir(capturar(p, base))
        elif args.comando == "repo":
            from sq_repo import ler_repo
            emitir(ler_repo(p, base))
        elif args.comando == "arte":
            from sq_arte import renderizar
            emitir(renderizar(p, base))
        elif args.comando == "pacote":
            from sq_arte import pacote
            emitir(pacote(p, base))
        elif args.comando == "fotos":
            from sq_fotos import analisar
            emitir(analisar(p, base))
        elif args.comando == "reel":
            from sq_reel import renderizar_reel
            emitir(renderizar_reel(p, base))
        elif args.comando == "contato":
            from sq_reel import contato_cmd
            emitir(contato_cmd(p, base))
        elif args.comando == "historico":
            from sq_historico import historico
            emitir(historico(p, base))
        elif args.comando == "trilha":
            from sq_audio import trilha_cmd
            emitir(trilha_cmd(p, base))
        elif args.comando == "miniatura":
            from sq_miniatura import miniatura_cmd
            emitir(miniatura_cmd(p, base))
        elif args.comando == "ritmo":
            from sq_ritmo import ritmo_cmd
            emitir(ritmo_cmd(p, base))
        elif args.comando == "copy":
            from sq_copy import copy_cmd
            emitir(copy_cmd(p, base))
        elif args.comando == "vivo":
            from sq_vivo import carrossel_vivo
            emitir(carrossel_vivo(p, base))
        elif args.comando == "gemini":
            from sq_gemini import gemini
            emitir(gemini(p, base))
        elif args.comando == "cinema":
            from sq_cinema import cinema_cmd
            emitir(cinema_cmd(p, base))
        elif args.comando == "diagnostico":
            from sq_diag import diagnostico
            emitir(diagnostico())
    except ErroSquad as e:
        erro_fatal(e)
    except Exception as e:  # erro inesperado: devolve o traceback para o agente corrigir
        emitir({"ok": False, "erro": f"{type(e).__name__}: {e}", "traceback": traceback.format_exc()[-3000:]})
        sys.exit(1)


if __name__ == "__main__":
    main()
