import json # salvar os dados

# varre as vendas e busca só as ativas
def buscar_venda_ativa(vendas, numero_pedido):
    for venda in vendas:
        if venda["pedido"] == numero_pedido and venda["status"] == "ativa":
            return venda
    return None

# verifica se numero do pedido ou mesa esta livre para nova venda ativa
def pedido_disponivel(vendas, numero_pedido):
    venda = buscar_venda_ativa(vendas, numero_pedido)
    return venda is None

# busca um ingresso vendido
def buscar_ingresso(vendas, codigo):
    ingresso_cancelado = None
    for venda in vendas:
        for ingresso in venda["ingressos"]:
            if ingresso["codigo"] == codigo:
                if venda["status"] == "ativa":
                    return ingresso
                if ingresso_cancelado is None:
                    ingresso_cancelado = ingresso
    return ingresso_cancelado

# gera o codigo da mesa ou ingresso
def gerar_codigo(tipo, identificador, indice):
    prefixo = "M" if tipo.upper() == "MESA" else "I"
    return f"{prefixo}{identificador}-{indice:02d}"

# registro inicial venda e status
def registrar_venda(vendas, numero_pedido, comprador, empresa, titulares, tipo="MESA"):
    if numero_pedido <= 0:
        return False, "Número do pedido inválido."
    if not pedido_disponivel(vendas, numero_pedido):
        return False, "Mesa já vendida."
    if comprador.strip() == "":
        return False, "Nome do comprador vazio."
    if empresa.strip() == "":
        return False, "Nome da empresa vazio."
    if len(titulares) == 0:
        return False, "Informe ao menos um titular."
    for nome in titulares:
        if nome.strip() == "":
            return False, "Há titular com nome vazio."

    ingressos = []
    posicao = 1
    for nome in titulares:
        ingressos.append({
            "titular": nome.strip(),
            "codigo": gerar_codigo(tipo, numero_pedido, posicao),
            "status": "nao_utilizado",
        })
        posicao += 1

    venda = {
        "pedido": numero_pedido,
        "status": "ativa",
        "comprador": comprador.strip(),
        "empresa": empresa.strip(),
        "pagamento": "pendente",
        "ingressos": ingressos,
    }
    vendas.append(venda)
    return True, "Venda registrada."


# vê vendas ativas e atualiza estado dela para pago
def confirmar_pagamento(vendas, numero_pedido):
    venda = buscar_venda_ativa(vendas, numero_pedido)
    if venda is None:
        return False, "Mesa sem venda ativa."
    if venda["pagamento"] != "pendente":
        return False, "Pagamento não está pendente."
    venda["pagamento"] = "pago"
    return True, "Pagamento confirmado."


# cancela venda ativa, se ja pago, tem reembolso, se nao so cancela, impede cancelamento se ja está no evento
def cancelar_pedido(vendas, numero_pedido):
    venda = buscar_venda_ativa(vendas, numero_pedido)
    if venda is None:
        return False, "Mesa sem venda ativa."

    for ingresso in venda["ingressos"]:
        if ingresso["status"] == "utilizado":
            return False, "Mesa com ingresso já utilizado."

    venda["status"] = "cancelada"
    for ingresso in venda["ingressos"]:
        ingresso["status"] = "cancelado"

    if venda["pagamento"] == "pago":
        venda["pagamento"] = "reembolso_pendente"
    else:
        venda["pagamento"] = "cancelado"
    return True, "Mesa cancelada."

# varre a lista de venda ja cancelada e atualiza o pagamento
def registrar_reembolso(vendas, numero_pedido):
    for venda in vendas:
        if venda["pedido"] == numero_pedido and venda["pagamento"] == "reembolso_pendente":
            venda["pagamento"] = "reembolsado"
            return True, "Reembolso registrado."
    return False, "Mesa sem reembolso pendente."

# controle de acesso
def validar_entrada(vendas, codigo):
    codigo = codigo.strip().upper()
    ingresso = buscar_ingresso(vendas, codigo)

    if ingresso is None:
        return False, "Código inexistente."
    if ingresso["status"] == "utilizado":
        return False, "Ingresso já utilizado."
    if ingresso["status"] == "cancelado":
        return False, "Ingresso cancelado."

    ingresso["status"] = "utilizado"
    return True, "Entrada liberada: " + ingresso["titular"]

# salva tudo no json
def salvar_vendas(vendas, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(vendas, arquivo, ensure_ascii=False, indent=2)

# carrega o json na memoria ram
def carregar_vendas(caminho):
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            vendas = json.load(arquivo)
    except FileNotFoundError:
        return True, []
    except json.JSONDecodeError:
        return False, "Arquivo de vendas corrompido."
    return True, vendas

# gera um "comprovante" de um ingresso
def emitir_ingresso(venda, ingresso, nome_evento, tipo="MESA"):
    linhas = [
        f"INGRESSO - {nome_evento}",
        f"Titular: {ingresso['titular']}",
    ]
    if tipo == "MESA":
        linhas.append(f"Mesa: {venda['pedido']}")
    else:
        linhas.append(f"Pedido: {venda['pedido']}")

    linhas.append(f"Código: {ingresso['codigo']}")
    return "\n".join(linhas)
