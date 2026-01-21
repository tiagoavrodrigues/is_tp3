import csv
import json
import xml.etree.ElementTree as ET

JSON_MAP: str = 'product_map.json'

FILE: str = 'products.csv'
OUTPUT_FILE: str = 'products.csv'

def load_mapper(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

mapper_json = load_mapper(JSON_MAP)

# ==========================================
# 3. O MOTOR DE TRANSFORMAÇÃO (Genérico)
# ==========================================

def aplicar_mapeamento(elemento_pai, estrutura_map, dados_linha):
    """
    Função recursiva que lê o mapper e preenche o XML.
    """
    for chave_xml, valor_map in estrutura_map.items():

        # CASO 1: Atributo (começa com @)
        if chave_xml.startswith("@"):
            nome_atributo = chave_xml[1:] # Remove o @
            # Busca o valor na linha do CSV. Se não achar, usa string fixa.
            valor = dados_linha.get(valor_map, valor_map)
            elemento_pai.set(nome_atributo, str(valor))

        # CASO 2: Estrutura Aninhada (Dicionário) -> RECURSÃO
        elif isinstance(valor_map, dict):
            novo_elemento = ET.SubElement(elemento_pai, chave_xml)
            # A mágica acontece aqui: a função chama a si mesma para resolver o filho
            aplicar_mapeamento(novo_elemento, valor_map, dados_linha)

        # CASO 3: Valor Simples (Texto)
        else:
            novo_elemento = ET.SubElement(elemento_pai, chave_xml)
            # Se o valor do mapa bater com uma coluna do CSV, usa o dado do CSV
            # Se não (ex: "SistemaLegado"), usa o valor fixo escrito no JSON
            if valor_map in dados_linha:
                novo_elemento.text = str(dados_linha[valor_map])
            else:
                novo_elemento.text = str(valor_map)

def converter_csv_para_xml(csv_path=FILE, json_mapper=JSON_MAP, xml_path=OUTPUT_FILE) -> None:
    # Carregar configurações
    with open(json_mapper, "r", encoding="utf-8") as f:
        config = json.load(f)

    # Criar raiz do XML
    root = ET.Element(config["root"])

    # Processar cada linha
    with open(csv_path, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for linha in reader:
          # Cria a tag do item (ex: <Cliente>)
          item_element = ET.SubElement(root, config["item"])
          # Chama o motor para preencher este item
          aplicar_mapeamento(item_element, config["schema"], linha)

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ", level=0)
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
