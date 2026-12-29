# Publicação automática — Atalho Studio (@atalho2027)

O GitHub publica os posts sozinho, no horário certo, pela API oficial da Meta. Funciona com o PC desligado.

- `schedule.json`: o calendário (data, hora, formato, arquivo e legenda).
- `media/`: os vídeos, capas e imagens.
- `published.json`: o que já foi publicado (o robô atualiza sozinho).
- `publish.py` + `.github/workflows/publicar.yml`: o robô, que roda a cada 10 minutos.

O token **nunca** vai no chat nem em arquivo: ele fica só nos Segredos do GitHub.

---

## 1. Ligar a @atalho2027 a uma Página do Facebook

1. No app do Instagram, confirme que a conta é **Profissional** (Configurações > Tipo de conta).
2. Crie uma Página no Facebook chamada "Atalho Studio" (se ainda não existir).
3. No Instagram, vá em **Central de Contas** e conecte a @atalho2027 a essa Página.

## 2. Gerar o token que não expira (usando o mesmo app da Meta da FC)

1. Abra o **Graph API Explorer**: https://developers.facebook.com/tools/explorer
2. Em **Meta App**, escolha o mesmo app usado na FC.
3. Em **User or Page**, escolha **Get User Access Token** e marque estas permissões:
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`.
4. Clique em **Generate Access Token**. Na janela da Meta, marque a **Página Atalho Studio** e a **@atalho2027**.
5. Abra a **Ferramenta de Token de Acesso**: https://developers.facebook.com/tools/debug/accesstoken
   Cole o token, clique em **Depurar** e depois em **Estender token de acesso**. Copie o token novo (dura 60 dias).
6. Volte ao Explorer, cole esse token novo no campo do token e consulte:
   `me/accounts?fields=name,access_token,instagram_business_account`
7. Na linha da Página **Atalho Studio**, anote:
   - `access_token`: este é o **IG_TOKEN** (token da Página, não expira).
   - `instagram_business_account.id`: este é o **IG_USER_ID**.
8. Confira: cole o IG_TOKEN no depurador. Em **Expira** tem que aparecer **Nunca**.

## 3. Criar o repositório no GitHub

1. github.com > **New repository**, nome `atalho-instagram-auto`, **Public**.
   O repositório precisa ser público para o GitHub Pages servir os arquivos para a Meta. Lá só ficam posts que vão ser publicados mesmo; o token fica nos Segredos, que ninguém vê.
2. **Add file > Upload files**: arraste `publish.py`, `schedule.json`, `published.json`, `README.md`, `.nojekyll` e a pasta `media` inteira. Clique em **Commit changes**.
3. A pasta `.github` às vezes não sobe arrastando, porque é oculta. Se isso acontecer: **Add file > Create new file**, digite o nome `.github/workflows/publicar.yml`, cole o conteúdo do arquivo e clique em **Commit**.

## 4. Ligar o GitHub Pages

**Settings > Pages > Build and deployment > Source: Deploy from a branch > Branch: main / (root) > Save.**
Espere 1 ou 2 minutos.

## 5. Colocar os segredos

**Settings > Secrets and variables > Actions > New repository secret**. Crie dois:

- `IG_USER_ID`: o número do item 2.7
- `IG_TOKEN`: o token da Página do item 2.7

## 6. Testar (não publica nada)

1. **Actions > Publicar no Instagram > Run workflow**, deixe **"Só testar"** marcado e clique em **Run**.
2. Abra a execução. Tem que aparecer `Conta conectada: @atalho2027` e `46/46 arquivos acessíveis no Pages`.

Se deu certo, acabou. O robô passa a publicar sozinho no horário de cada post.

---

## No dia a dia

- **Atraso:** o GitHub pode atrasar de 5 a 15 minutos em relação ao horário marcado. É normal.
- **Cancelar um post:** apague o bloco dele no `schedule.json` (botão de lápis no GitHub).
- **Mudar horário ou legenda:** edite o `when` ou o `caption` no `schedule.json`.
- **Falha:** se um post der erro, o GitHub manda e-mail e tenta de novo nas próximas execuções, por até 6 horas.
- **Posts novos:** é só mandar os arquivos para `media/` e acrescentar os blocos no `schedule.json` (o Claude monta isso pra você).

## Stories com enquete, caixinha ou quiz: postar pelo celular

A API da Meta não coloca figurinhas interativas. Esses stories estão na pasta `3-Stories` do pacote; poste e adicione a figurinha no app:

| Data | Hora | Story | Figurinha |
|---|---|---|---|
| 30/12 | 21h | Story-01-Enquete-fatura | Enquete |
| 02/01 | 21h | Story-05-Enquete-emprestimo | Enquete |
| 03/01 | 19h | Story-07-Caixinha-janeiro | Caixinha de perguntas |
| 04/01 | 21h | Story-08-Enquete-parcelas | Enquete |
| 06/01 | 12h | Story-09-Quiz-20-reais | Quiz |
| 09/01 | 11h | Story-10-Enquete-gastador | Enquete |
| 10/01 | 21h | Story-11-Enquete-casal | Enquete |
| 12/01 | 20h | Story-12-Caixinha-casal | Caixinha de perguntas |

Os outros stories (episódio novo, comenta planilha, Feliz 2027, elenco) saem sozinhos, 10 minutos depois do post do dia.
