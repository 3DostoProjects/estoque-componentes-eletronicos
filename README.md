# Estoque de Componentes Eletrônicos

Controle de estoque para componentes eletrônicos: o que você tem, quanto tem, em que gaveta está e o que está acabando.

Material aberto e gratuito para consulta, estudo e download. É a minha forma de retribuir o que aprendi com a comunidade open source.

## O que faz

- **Mostra o resumo:** total de itens, valor do estoque, categorias e quantos itens têm menos de 5 unidades.
- **Encontra rápido:** busca por nome, filtro por categoria e ordenação.
- **Guarda o que importa:** quantidade, localização, valor, observações e link do datasheet.
- **Funciona no celular:** dá para consultar na bancada.
- **Tem API pronta:** a documentação interativa abre em `/docs`.

## Como funciona

```text
Navegador --> FastAPI --> SQLite (um arquivo só)
```

## Como usar

Com Docker:

```bash
docker compose up -d --build
```

Ou com Python 3.12:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

Abra http://localhost:8000 e clique em **Novo Componente**.

## Onde ficam os dados

No Docker, em um volume chamado `estoque`, que continua lá quando você atualiza ou para o sistema. Para copiar o banco:

```bash
docker compose cp app:/data/inventory.db ./copia-do-estoque.db
```

Sem Docker, o arquivo é o `inventory.db`, na pasta do projeto. O `.gitignore` deixa os dois de fora.

## API

| Método e caminho | O que faz |
| --- | --- |
| `GET /api/items?q=resistor&category=Resistores` | Lista, com busca e filtro |
| `POST /api/items` | Cadastra |
| `PUT /api/items/{id}` | Atualiza |
| `DELETE /api/items/{id}` | Exclui |
| `GET /api/stats` | Números do resumo |

## Segurança

**Não tem login.** Quem abre a página vê e altera o estoque. Por padrão, só o próprio computador acessa. Para usar no celular, abra para a rede de casa com `BIND=0.0.0.0 docker compose up -d`, só em rede privada e nunca direto na internet.

A página carrega o Tailwind CSS e as fontes da internet.

## Licença

MIT. Veja o arquivo [LICENSE](LICENSE). FastAPI, SQLAlchemy e Tailwind CSS são baixados à parte e têm as próprias licenças.

---

**Dostoiewsky Carvalho** | [DostoLab Tecnologia LTDA](https://dostolab.com.br)
