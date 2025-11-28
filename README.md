-----

# Middleware de Integração REST com Criptografia IDEA

Este projeto implementa um **Middleware em Python** que atua como intermediário entre um cliente externo (via REST API) e um **Sistema Legado** simulado (arquivo XML). O sistema recebe dados em JSON, aplica criptografia **IDEA (International Data Encryption Algorithm)** em dados sensíveis (CPF) e armazena as informações em XML.

## 📋 Funcionalidades

  * **Recebimento de Dados:** API REST (Flask) que aceita payloads JSON.
  * **Integração com Legado:** Conversão automática de JSON para XML e persistência em arquivo.
  * **Segurança:** Criptografia do campo `CPF` antes do armazenamento.
  * **Recuperação de Dados:** Busca por ID, desencriptação automática e retorno em JSON.
  * **Protocolo:** Utilização do algoritmo IDEA operando em **modo CTR (Counter Mode)**, permitindo cifrar strings de tamanho arbitrário sem necessidade de *padding* complexo.

## 🛠️ Tecnologias Utilizadas

  * **Python 3.x**
  * **Flask** & **Flask-RESTful**: Para criação da API.
  * **xml.dom.minidom**: Para manipulação de arquivos XML.
  * **Algoritmo IDEA (Custom Implementation)**: Lógica matemática de cifragem de blocos de 64 bits.

## 🚀 Como Executar

### 1\. Pré-requisitos

Certifique-se de ter o Python instalado. Em seguida, instale as dependências do Flask:

```bash
pip install flask flask-restful
```

### 2\. Estrutura de Arquivos

Mantenha os arquivos na mesma pasta:

  * `middleware_api.py`: O servidor da API.
  * `idea_crypto.py`: O módulo com a lógica matemática de criptografia.

### 3\. Rodando a Aplicação

Execute o servidor middleware:

```bash
python middleware_api.py
```

*O servidor iniciará em `http://127.0.0.1:5000`.*

-----

## 🔌 Endpoints da API

### 1\. Cadastrar Cliente (POST)

Envia os dados para serem processados, criptografados e salvos no XML.

  * **URL:** `/api/clientes`
  * **Body (JSON):**
    ```json
    {
        "Id": 101,
        "Nome": "João da Silva",
        "Email": "joao@email.com",
        "CPF": "123.456.789-00"
    }
    ```
  * **Comportamento:** O CPF será salvo no XML como uma string hexadecimal criptografada (ex: `a1b2c3...`).

### 2\. Consultar Cliente (GET)

Busca os dados no XML, descriptografa o CPF e retorna o JSON limpo.

  * **URL:** `/api/clientes/<id>`
  * **Exemplo:** `/api/clientes/101`
  * **Retorno (JSON):**
    ```json
    {
        "Id": "101",
        "Nome": "João da Silva",
        "Email": "joao@email.com",
        "CPF": "123.456.789-00"
    }
    ```

-----

## 🔐 Detalhes da Criptografia

Para este projeto, foi utilizada uma implementação acadêmica do algoritmo **IDEA**.

### Por que Modo CTR (Counter Mode)?

O algoritmo IDEA nativamente cifra blocos de 64 bits (8 bytes). Como um CPF é uma string de tamanho variável e não necessariamente múltiplo de 8 bytes, utilizamos o **Modo CTR**.

1.  **Funcionamento:** Em vez de cifrar o dado diretamente, ciframos um "contador" (nonce + índice).
2.  **XOR:** O resultado da cifragem do contador é combinado (XOR) com o texto original (CPF).
3.  **Vantagem:** Isso transforma o IDEA em uma *stream cipher*, permitindo criptografar e descriptografar usando exatamente a mesma função de encriptação, simplificando a implementação matemática.

<!-- end list -->

  * **Chave utilizada (Hardcoded):** `1234567890ABCDEF` (128 bits).

-----

## 📂 Exemplo do Arquivo XML Gerado (`dadosClientes.xml`)

```xml
<?xml version="1.0" ?>
<clientes>
  <cliente>
    <Id>101</Id>
    <Nome>João da Silva</Nome>
    <Email>joao@email.com</Email>
    <CPF>8f4a2b1c9d3e...</CPF>
  </cliente>
</clientes>
```

-----

## 📝 Autor
**Leonardo Roncolato**

Projeto desenvolvido como exercício de Sistemas Distribuídos e Criptografia.