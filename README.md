# Aqui! — Backend

Backend desenvolvido para suportar a aplicação móvel **Aqui!**.

A aplicação foi pensada para ser executada integralmente através de **Docker**, garantindo um ambiente consistente e independente do sistema operativo.
Backend construida com recurso a ferramentas IA.

---

## Requisitos

Antes de começar, certifique-se de conter instalado:

- [Docker Engine](https://docs.docker.com/engine/install/)
- Docker Compose (já incluído nas versões recentes do Docker)

> Não é necessário instalar linguagens, frameworks ou bases de dados manualmente — tudo é gerido pelos containers.

---

## Obter o projeto

Clonar o repositório:

```bash
git clone https://github.com/GoncaloC25/aqui_backend.git
```

Entra na pasta do projeto (por defeito aqui_backend):

```bash
cd aqui_backend
```

---

## Executar a aplicação

Dentro da pasta do projeto, execute:

```bash
docker compose up
```

O Docker irá automaticamente:
- Construir as imagens necessárias
- Criar os containers
- Configurar as dependências
- Iniciar o backend

Na primeira execução poderá demorar um pouco mais, pois as imagens ainda não existem localmente.

---

## Parar a aplicação

Para parar o backend:

```
CTRL + C
```

Ou, em segundo plano:

```bash
docker compose down
```
