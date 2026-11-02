"""Gera os specs dos 6 videos (v = celular 9:16, h = computador 16:9) a partir do roteiro aprovado."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
D = 'conteudo/2026-11-01'
CTA = {"contato": False}  # sem botao e sem contato por enquanto (pedido do cliente, 02/11/2026)
V = [
 {"n": 1, "slug": "visao-geral", "seed": 11, "etiqueta": "1/6 · VISÃO GERAL",
  "gancho": "Um celular para a farmácia inteira *não dá*.",
  "telas": [("inbox-lista", "Todos os seus WhatsApps numa tela", "Balcão, Entregas e filiais juntos. A resposta sai pelo mesmo número."),
            ("ana-sug", "A IA responde ou sugere", "Você escolhe: ela sugere e a equipe envia, ou ela mesma responde."),
            ("receita-dados", "Receita por foto, lida pela IA", "Medicamentos, posologia, médico e CRM organizados para conferir."),
            ("receita-validar", "A IA não valida receita", "Ela lê e alerta. Quem valida é o farmacêutico ou o administrador."),
            ("painel-kpis", "Você vê o dia da farmácia", "Quem está esperando resposta, quem já está em atendimento e muito mais."),
            ("celular-computador", "No celular e no computador", "Abre no navegador ou instala como app no celular.")],
  "cta": "Veja o Talk Farma *funcionando*"},
 {"n": 2, "slug": "atendimento", "seed": 23, "etiqueta": "2/6 · ATENDIMENTO",
  "gancho": "Receita, entrega e balcão no mesmo WhatsApp? *Cada um na sua fila*.",
  "telas": [("inbox-filas", "Cada conversa tem sua fila", "Abertos, Aguardando, Receitas, Entrega, Meus e Finalizados."),
            ("filtro", "Filtre por número de WhatsApp", "Veja só o Balcão ou só as Entregas, com um toque."),
            ("busca", "Ache o cliente pelo nome", "Digite o nome ou o telefone e a conversa aparece."),
            ("barra", "Digite / e responda rápido", "Os textos que a equipe repete o dia todo, prontos num atalho."),
            ("ana-anexo", "Envie anexos na conversa", "Mande arquivos sem sair do atendimento e sem pegar outro celular."),
            ("transferir", "Passe para um colega", "Escolha a pessoa ou a fila. O histórico vai junto."),
            ("finalizados", "Resolveu? Finalize", "A conversa sai da fila e vai para Finalizados.")],
  "cta": "Veja o atendimento *por dentro*"},
 {"n": 3, "slug": "ia", "seed": 37, "etiqueta": "3/6 · A IA",
  "gancho": "Você decide *quanto* a IA faz sozinha.",
  "telas": [("modos", "Dois modos: Copiloto ou Automático", "Você escolhe quanto a IA faz e pode mudar quando quiser."),
            ("ana-sug", "Copiloto: a IA sugere a resposta", "O atendente confere e envia em 1 clique. Nenhuma resposta da IA sai sem ele."),
            ("lucas", "Automático: a IA responde o cliente", "Quando precisa de alguém, ela chama a equipe para assumir."),
            ("numero-modo", "Um modo para cada número", "Copiloto no Balcão, Automático nas Entregas. Ou um só para tudo."),
            ("horario", "Defina o horário de atendimento", "Fora do horário a IA não responde. Você escolhe se atende aos domingos."),
            ("mensagens", "Boas-vindas e aviso de ausência", "Fora do horário o cliente é avisado, sem gastar crédito de IA.")],
  "cta": "Veja os dois modos *funcionando*"},
 {"n": 4, "slug": "receitas", "seed": 41, "etiqueta": "4/6 · RECEITAS",
  "gancho": "A IA lê a receita, mas *nunca valida*.",
  "telas": [("jose-foto", "O cliente manda a foto da receita", "O cliente manda a foto e a conversa vai para a fila Receitas."),
            ("receita-dados", "A IA lê e organiza os dados", "Medicamento, posologia, paciente, médico, CRM e data, prontos para conferir."),
            ("receita-conf", "Mostra a confiança da leitura", "Você vê o quanto a IA tem certeza do que leu."),
            ("receita-alerta", "Alerta de controle especial", "Quando a IA reconhece um medicamento da Portaria 344/98, ele aparece sinalizado."),
            ("receita-validar", "Atendente não valida receita", "Só farmacêutico ou administrador valida. Você define quem tem esse acesso."),
            ("receita-check", "Confirme a retenção da via original", "No controlado, só valida depois de marcar a retenção da via original.")],
  "passos": ("A IA nunca valida *sozinha*", ["Cliente manda a foto", "IA lê e sinaliza", "Farmacêutico confere", "Valida ou recusa"]),
  "cta": "Veja uma receita *sendo conferida*"},
 {"n": 5, "slug": "gestao", "seed": 53, "etiqueta": "5/6 · GESTÃO",
  "gancho": "Quantos clientes ficaram *sem resposta* hoje?",
  "telas": [("painel-tabs", "Hoje, 7 dias ou 30 dias", "Escolha o período e veja como o atendimento andou."),
            ("painel-kpi1", "Quem está esperando resposta agora", "Aguardando e em atendimento, sem abrir conversa por conversa."),
            ("painel-kpi2", "Finalizados, tempo médio e receitas", "O tempo médio de cada atendimento e quantas receitas foram validadas."),
            ("grafico", "Mensagens por hora: IA e equipe", "Veja os horários de pico e quanto a IA respondeu em cada um."),
            ("equipe-painel", "Desempenho de cada atendente", "Em andamento, finalizados e tempo médio de cada pessoa."),
            ("contatos", "Contatos da farmácia organizados", "Seus clientes do WhatsApp numa lista, fáceis de encontrar."),
            ("equipe", "Cada pessoa com seu papel", "Administrador, farmacêutico ou atendente: cada papel com o acesso certo.")],
  "cta": "Veja o painel *por dentro*"},
 {"n": 6, "slug": "como-comecar", "seed": 67, "etiqueta": "6/6 · COMO COMEÇAR",
  "gancho": "Para começar, basta *ler um QR Code*.",
  "telas": [("qr", "Conecte o número lendo um QR Code", "Abra o WhatsApp no celular, vá em Aparelhos conectados e aponte a câmera."),
            ("numeros", "Precisa de mais números? Adicione", "Entregas, filial, outro balcão. Cada um com seu nome na tela."),
            ("add-numero", "O custo aparece antes de confirmar", "Antes de adicionar um número extra, você vê a nova mensalidade."),
            ("painel-cred", "Créditos de IA sob controle", "Você acompanha o consumo e recebe aviso antes de acabar."),
            ("celular-computador", "No celular e no computador", "Funciona no navegador e instala como app, sem loja de aplicativos."),
            ("escuro", "Tema claro ou escuro", "Escolha o que fica melhor para a luz do seu balcão.")],
  "passos": ("Do pedido ao *primeiro atendimento*", ["Peça a demonstração", "Escolha seu plano", "Leia o QR Code", "Comece a atender"]),
  "cta": "Peça sua demonstração"},
]

def spec(v, f, previa=False):
    cenas = [{"tipo": "gancho", "texto": v["gancho"], "etiqueta": v["etiqueta"]}]
    for i, (tela, tit, txt) in enumerate(v["telas"]):
        c = {"tipo": "imagem", "imagem": f"{D}/telas/{f}-{tela}.png", "titulo": tit, "texto": txt, "batidas": 14}
        if f == 'h':
            c["legenda"] = "lateral"
        if i == len(v["telas"]) // 2:
            c["drop"] = True
        cenas.append(c)
    if v.get("passos"):
        cenas.append({"tipo": "passos", "titulo": v["passos"][0], "passos": v["passos"][1], "batidas": 12})
    cenas.append({"tipo": "cta", "titulo": v["cta"].replace("*", ""), **CTA, "batidas": 10})
    cenas[0]["batidas"] = 7
    if f == 'h':  # 16:9: sem zoom de camera no texto puro (o zoom empurrava o texto para fora da area segura)
        for c in cenas:
            if c["tipo"] in ("gancho", "cta", "passos"):
                c["camera"] = [1.0, 1.0]
    s = {"formato": "reels" if f == 'v' else "paisagem", "seed": v["seed"], "estilo": "escuro",
         "musica": {"estilo": "house"}, "cenas": cenas,
         "saida": f"{D}/video{v['n']}-{v['slug']}-{'celular' if f == 'v' else 'computador'}.mp4"}
    return s

if __name__ == '__main__':
    for v in V:
        for f in ('v', 'h'):
            nome = f"video{v['n']}-{'celular' if f == 'v' else 'computador'}.json"
            json.dump(spec(v, f), open(os.path.join(AQUI, nome), 'w'), ensure_ascii=False, indent=1)
    print('ok')
