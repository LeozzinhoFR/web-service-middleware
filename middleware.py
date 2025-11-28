# middleware_api.py
from flask import Flask, request
from flask_restful import Api, Resource
from xml.dom import minidom
import os
import idea_crypto  # Importa o módulo de criptografia criado acima

app = Flask(__name__)
api = Api(app)

ARQUIVO_LEGADO = "dadosClientes.xml"


# Função auxiliar para salvar no XML (Simulando envio ao Legado)
def salvar_no_legado(dados_dict):
    if os.path.exists(ARQUIVO_LEGADO):
        doc = minidom.parse(ARQUIVO_LEGADO)
        root = doc.documentElement
    else:
        doc = minidom.Document()
        root = doc.createElement('clientes')
        doc.appendChild(root)

    novo_cliente = doc.createElement('cliente')

    # Campos que vamos salvar
    campos = ['Id', 'Nome', 'Email', 'CPF']

    for campo in campos:
        tag = doc.createElement(campo)
        valor_original = str(dados_dict.get(campo, ''))

        # LÓGICA DE CRIPTOGRAFIA
        # Se o campo for CPF, nós encriptamos antes de escrever no XML
        if campo == 'CPF' and valor_original:
            valor_final = idea_crypto.encrypt_string(valor_original)
        else:
            valor_final = valor_original

        texto = doc.createTextNode(valor_final)
        tag.appendChild(texto)
        novo_cliente.appendChild(tag)

    root.appendChild(novo_cliente)

    # Formatação e Salvamento
    xml_str = doc.toprettyxml(indent="  ")
    xml_str = "\n".join([line for line in xml_str.split('\n') if line.strip()])

    with open(ARQUIVO_LEGADO, "w", encoding="utf-8") as f:
        f.write(xml_str)


# Função auxiliar para ler do XML (Simulando resposta do Legado)
def buscar_no_legado(id_busca):
    if not os.path.exists(ARQUIVO_LEGADO):
        return None

    doc = minidom.parse(ARQUIVO_LEGADO)
    clientes = doc.getElementsByTagName("cliente")

    for cliente in clientes:
        id_tag = cliente.getElementsByTagName("Id")[0]
        if id_tag.firstChild.data == str(id_busca):
            # Encontrou! Vamos extrair os dados
            dados = {}
            for campo in ['Id', 'Nome', 'Email', 'CPF']:
                tag = cliente.getElementsByTagName(campo)[0]
                valor = tag.firstChild.data if tag.firstChild else ""

                # LÓGICA DE DESCRIPTOGRAFIA
                # Se for CPF, precisamos descriptografar para devolver ao cliente
                if campo == 'CPF' and valor:
                    try:
                        dados[campo] = idea_crypto.decrypt_string(valor)
                    except:
                        dados[campo] = "Erro na descriptografia"
                else:
                    dados[campo] = valor
            return dados
    return None


# --- RESOURCES DA API ---

class ClientesResource(Resource):
    def post(self):
        # 1. Recebe JSON
        dados = request.get_json()
        if not dados:
            return {"erro": "JSON inválido"}, 400

        try:
            # 2. Processa (Converte XML + Criptografa + Salva)
            salvar_no_legado(dados)

            # 3. Retorna sucesso
            return {
                "status": "sucesso",
                "mensagem": "Cliente enviado ao sistema legado.",
                "nota": "O CPF foi criptografado no banco de dados."
            }, 201
        except Exception as e:
            return {"erro": str(e)}, 500


class ClienteUnicoResource(Resource):
    def get(self, id):
        # 1. Busca no legado (Lê XML + Descriptografa)
        cliente = buscar_no_legado(id)

        if cliente:
            return cliente, 200
        else:
            return {"erro": "Cliente não encontrado"}, 404


# Rotas
api.add_resource(ClientesResource, '/api/clientes')
api.add_resource(ClienteUnicoResource, '/api/clientes/<int:id>')

if __name__ == '__main__':
    app.run(debug=True, port=5000)