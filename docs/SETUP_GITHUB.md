# Publicar o projeto no GitHub

> O `.gitignore` já protege os dados reais (CSVs) — eles **não** serão enviados.

## 1. Inicializar o repositório (na raiz do projeto)

```bash
git init
git add .
git commit -m "feat: análise de assistência técnica de semijoias (pipeline + relatório + app)"
```

Confirme que nenhum CSV entrou no commit:

```bash
git status --short        # não deve listar *.csv da pasta de dados
git ls-files | grep -i ".csv$"   # idealmente vazio
```

## 2. Criar o repositório remoto e enviar

Com o GitHub CLI (`gh`):

```bash
gh repo create assistencia-tecnica-semijoias --private --source=. --push
```

Ou manualmente: crie o repositório vazio em github.com e depois:

```bash
git remote add origin https://github.com/<seu-usuario>/assistencia-tecnica-semijoias.git
git branch -M main
git push -u origin main
```

## 3. Boas práticas

- Mantenha os dados reais fora do Git (já configurado).
- Para um repositório público de portfólio, gere uma **amostra anonimizada**
  em `data/sample/` (nomes trocados por fictícios) e versione apenas ela.
- Use branches por feature (`git checkout -b feature/streamlit`).
