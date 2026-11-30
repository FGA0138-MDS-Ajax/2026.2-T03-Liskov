# TweetSentBR — origem, uso e obtenção local

**Projeto:** SentIA — Análise de Sentimentos em Português  
**Referências:** Issues [#1](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/1), [#3](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/3) e [#110](https://github.com/FGA0138-MDS-Ajax/2026.2-T03-Liskov/issues/110)

## 1. O que é o TweetSentBR

O **TweetSentBR** é um corpus de tweets em português brasileiro criado por Brum e Nunes (2018). As mensagens foram anotadas por múltiplos avaliadores em três classes:

- **Positivo:** manifestação de reação ou avaliação positiva sobre o assunto principal.
- **Negativo:** manifestação de reação ou avaliação negativa sobre o assunto principal.
- **Neutro:** texto que não se enquadra nas classes positiva ou negativa, por exemplo, publicação objetiva, fora do assunto, irrelevante ou sem posicionamento claro.

A definição de neutro é uma característica importante do corpus: não representa uma nota mediana de produto, mas uma categoria de anotação de sentimento em publicações. A descrição e as instruções originais estão no [repositório oficial do TweetSentBR](https://github.com/brasileiras-pln/tweetSentBR) e no artigo [*Building a Sentiment Corpus of Tweets in Brazilian Portuguese* (LREC 2018)](http://www.lrec-conf.org/proceedings/lrec2018/summaries/389.html).

## 2. Arquivos disponibilizados pela fonte oficial

O repositório oficial não distribui livremente o texto completo das publicações. Ele disponibiliza identificadores de tweets e informações de anotação; a obtenção do texto depende de acesso autorizado à plataforma de origem e das regras aplicáveis aos dados.

O arquivo `get_ttsbr.py` presente atualmente no repositório oficial é um **placeholder**, não um procedimento de download funcional: o próprio código informa que está em atualização. Portanto, não se deve documentar esse script como se ele baixasse o corpus. Consulte o repositório oficial e seus mantenedores para confirmar os meios atualmente suportados de obtenção e as condições de uso.

**Importante:** os identificadores e rótulos públicos não equivalem ao CSV hidratado com o texto das mensagens. O SentIA precisa de um CSV local que contenha o texto para executar sua etapa de aquisição/classificação. Não tente contornar restrições de acesso ou de uso da plataforma.

## 3. Formato esperado pelo SentIA

O adaptador do SentIA lê o corpus em CSV. O formato mínimo aceito para esse uso é:

| Coluna | Obrigatória | Significado |
|---|---:|---|
| `texto` | Sim | Texto da publicação obtido por meio autorizado. |
| `rotulo` | Sim | Rótulo de referência: `positivo`, `negativo` ou `neutro`. |
| `fonte` | Sim | Identificação da origem, por exemplo `TweetSentBR`. |
| `id_origem` | Não | Identificador original, quando puder ser mantido de forma permitida. |
| `data_publicacao` | Não | Data original, quando disponível e validada. |

Exemplo apenas estrutural, com conteúdo fictício:

```csv
id_origem,texto,rotulo,fonte
id-exemplo-001,"Texto fictício para demonstrar o formato.",neutro,TweetSentBR
id-exemplo-002,"Outro texto fictício para demonstrar o formato.",positivo,TweetSentBR
```

O importador converte os rótulos para `POS`, `NEG` e `NEU`, preserva o texto original e gera um identificador determinístico quando a origem não fornece um ID utilizável. A data de publicação é opcional.

## 4. Onde manter o arquivo no ambiente local

Quando houver uma cópia local obtida de forma autorizada, salve-a no caminho esperado pelo adaptador:

```text
Datasets/
└── tweetsent.csv
```

Esse arquivo deve permanecer **local e fora do Git**. A regra `Datasets/tweetsent.csv` deve constar no `.gitignore`; não basta ignorar o arquivo se ele já estiver versionado — nesse caso, também é necessário removê-lo do índice do Git, preservando a cópia local do desenvolvedor.

Não envie textos hidratados em commits, Pull Requests, issues, capturas de tela ou logs públicos. Use apenas fixtures sintéticas nos testes automatizados e nos exemplos documentais. A distribuição de IDs e rótulos pela fonte original não deve ser interpretada como autorização para republicar os textos das mensagens.

## 5. Carregamento no SentIA

O caminho padrão é resolvido a partir da raiz do repositório, independentemente do diretório atual do terminal. Com o arquivo local presente, o corpus pode ser carregado assim:

```python
from src.processamento.aquisicao import carregar_tweetsentbr

# Carrega somente os primeiros cinco registros válidos.
registros = carregar_tweetsentbr(limite=5)

for registro in registros:
    print(
        registro["id_origem"],
        registro["rotulo_padronizado"],
        registro["texto_original"],
    )
```

Também é possível informar um caminho explícito:

```python
from src.processamento.aquisicao import carregar_tweetsentbr

registros = carregar_tweetsentbr(
    "Datasets/tweetsent.csv",
    limite=5,
)
```

Caso o arquivo não exista localmente, o carregamento deve retornar um erro de arquivo ausente. Isso é esperado em um clone limpo do repositório e não deve ser “resolvido” adicionando novamente o corpus hidratado ao Git.

## 6. Auditoria local

Para verificar integridade, esquema, distribuição de classes e duplicatas da cópia local, execute na raiz do projeto:

```powershell
uv run python scripts/auditar_datasets.py Datasets/tweetsent.csv
```

O relatório registra, entre outros itens, o hash SHA-256, tamanho, codificação, colunas, quantidade de registros importados/descartados, distribuição dos rótulos e grupos de textos duplicados ou conflitantes. O relatório pode conter caminhos locais; revise-o antes de compartilhar e não publique conteúdo textual de tweets.

### 6.1. Registro histórico da cópia legada utilizada pelo SentIA

A cópia hidratada que esteve anteriormente no repositório continha **8.530 registros** (3.953 positivos, 2.403 negativos e 2.174 neutros), em CSV com colunas `texto`, `rotulo` e `fonte`. Essa contagem descreve aquela cópia histórica específica; não é uma afirmação de que a fonte oficial disponibilize atualmente 8.530 textos nem uma garantia de que a mesma quantidade possa ser recuperada hoje.

A auditoria histórica também encontrou duplicatas e grupos com rótulos conflitantes. Por esse motivo, a distribuição deve ser revalidada sobre qualquer cópia local que venha a ser obtida; não se deve presumir que os números históricos se aplicam a uma nova recuperação.

## 7. Papel no treinamento e na avaliação do modelo

O TweetSentBR é uma fonte de aquisição e um corpus de referência relevante para o domínio de tweets em português brasileiro. Entretanto, o checkpoint utilizado pelo SentIA, `pysentimiento/bertweet-pt-sentiment`, foi ajustado com dados TweetSentBR. Portanto, uma avaliação feita com a mesma coleção, sem isolar uma partição independente e verificar a ausência de sobreposição, pode sofrer **vazamento de dados** e superestimar o desempenho.

A cópia hidratada anteriormente utilizada pelo projeto não preservava os IDs originais nem a partição oficial, logo não deve ser apresentada como conjunto independente de teste do checkpoint. Para avaliação de generalização, utilizar uma base externa e independente, com rótulos de referência documentados, ou comprovar a separação de exemplos antes de medir acurácia e métricas por classe.

## 8. Testes automatizados

Os testes da aquisição e da auditoria devem usar os arquivos sintéticos de `tests/fixtures/` ou arquivos temporários gerados no próprio teste. A suíte automatizada não deve depender da presença de `Datasets/tweetsent.csv` nem de acesso à API do Twitter/X.

Exemplos de execução:

```powershell
uv run pytest tests/test_aquisicao.py tests/test_auditoria_datasets.py -v
```

Assim, a CI pode validar parsing, normalização dos rótulos, preservação de texto, caminhos, erros, auditoria e duplicatas sem redistribuir o corpus original ou exigir credenciais externas.

## 9. Referência bibliográfica

BRUM, Henrico; NUNES, Maria das Graças Volpe. **Building a Sentiment Corpus of Tweets in Brazilian Portuguese**. In: *Proceedings of the Eleventh International Conference on Language Resources and Evaluation (LREC 2018)*. Miyazaki, Japão, 2018. Disponível em: [LREC Proceedings](http://www.lrec-conf.org/proceedings/lrec2018/summaries/389.html). Acesso em: 29 nov. 2026.

Repositório de dados e instruções originais: [brasileiras-pln/tweetSentBR](https://github.com/brasileiras-pln/tweetSentBR). A disponibilidade do identificador e do rótulo não implica autorização para redistribuir o texto hidratado dos tweets.
