# Material suplementar do TCC sobre o CLEAR

## Controle funcional e origem dos acervos

`controle/manifesto.jsonl` identifica os 558 arquivos do ensaio por caminho relativo, tamanho, SHA-256, datas declaradas e origem. `controle/oraculo.json` registra o gabarito. A origem do simulado é identificada pela coleta de novembro de 2026, pelos pacotes e pelo manifesto com hashes. A coleta não teve uma etiqueta única de versão.

| Fonte | Como identificar a coleta | Licença registrada |
| --- | --- | --- |
| [NapierOne](https://github.com/simonrdavies/NapierOne) | Pacotes por formato e URLs individuais. 47.602 arquivos do simulado e 33 do controle. | ENU e Open Government Licence v3.0, segundo a documentação arquivada dos pacotes. |
| [GOV.UK](https://www.gov.uk/help/reuse-govuk-content) | Publicações e anexos individuais. 158 arquivos do simulado. | Open Government Licence v3.0, sujeita às exceções do portal. |
| [World Bank OKR](https://www.worldbank.org/ext/en/legal/terms-conditions/open-knowledge-repository) | Identificadores e licenças por obra. 36.072 arquivos do simulado e quatro do controle. | Os quatro documentos do controle têm registro CC BY 3.0 IGO. No simulado, oito registros trazem condições CC BY e CC BY-NC simultâneas e três têm endereço NC/ND ambíguo. A licença deve ser conferida por obra antes de redistribuir. |

Em Windows, com Python 3.11 ou posterior, executar a partir deste diretório para gerar os 521 arquivos sintéticos em uma pasta nova:

```powershell
py -3 controle/gerar_sinteticos.py .\controle-local
```

O gerador confere tamanho e SHA-256 em memória antes de gravar cada arquivo e restaura as datas do manifesto. Para reproduzir os 558 arquivos, obter os 37 documentos das fontes indicadas quando houver autorização de acesso, conferir o SHA-256 e repor seus caminhos e datas. O ZIP do estudo e o acervo empresarial não são necessários para usar o subconjunto sintético. O gabarito integral usa a referência `2026-11-06T03:00:00+00:00`, 180 dias pelo último acesso e 1.048.576 bytes para o limite personalizado. As fronteiras virtuais listadas no oráculo são casos de metadados. A contagem desta publicação usa os registros históricos. A adaptação do gerador não foi executada como novo ensaio.

## Arquitetura, auditoria e versão

O [diagrama de sequência](arquitetura/sequencia_quarentena_restauracao.pdf) mostra quando o SQLite registra a intenção, quando ocorre a movimentação e quando o estado final é confirmado. A [identidade da compilação](arquitetura/Identidade_Compilacao.json) registra os SHA-256 das DLLs ensaiadas na revalidação de vínculos de 23/11/2026, com catálogo M3-3B-3 e SDK 10.0.402. A equivalência dessas DLLs com um commit publicado não foi demonstrada. O commit destes materiais identifica esta documentação, sem atribuir essa identidade ao binário.

O histórico organiza execuções, entradas, grupos de duplicatas e ocorrências. A auditoria guarda os caminhos, o hash e o estado de cada movimentação em banco separado. A gravação de estado e a transferência em NTFS ocorrem separadamente. A avaliação registrou 75 verificações funcionais no controle e 328 verificações de regressão em conjuntos distintos.

## Verificação independente de duplicatas

Em um volume Windows local, exportar o CSV de grupos do CLEAR para fora do acervo. O verificador espera as colunas `Grupo` e `Caminho`. Executar sobre o mesmo recorte autorizado:

```powershell
py -3 deduplicacao/conferir.py 'C:\Lab\Acervo' 'C:\Lab\duplicatas.csv' --separador ';'
```

O ponto de entrada usa as rotinas históricas de abertura com preservação de último acesso, agrupamento por tamanho, SHA-512 e comparação byte a byte. Os grupos são comparados como conjuntos de caminhos. Falhas de leitura são informadas e as classes de tamanho afetadas ficam fora da matriz de concordância. O [resultado histórico](deduplicacao/resultado_historico.json) contém somente agregados, pois o acervo empresarial e suas listagens têm circulação restrita.

## Estimativas históricas de custo

A [planilha CSV](custos/planilha_custos_historicos.csv) pode ser aberta no Excel com separador ponto e vírgula. O [relatório de premissas](custos/Etapa-2-Custos-e-Escolha-do-Destino.md), as capturas das tarifas, a PTAX e o JSON de saída preservam o cálculo de novembro de 2026. Os valores representam os cenários ilustrativos da Tabela 6. A variante Azure File Sync está separada em `hibrido_s2`. Saída para a internet é registrada em GB no arquivo histórico e recuperação Cool em GiB. Para recalcular, executar o script em uma cópia da pasta `custos`, pois ele regrava `estimativas_c2.json`.

```powershell
py -3 custos/calcular_cenarios.py
```

A sensibilidade do artigo usa 1.299.345.058 bytes de cópias excedentes, convertidos para GiB, com uma cópia mantida por grupo, operações e tráfego constantes e 1% de metadados em Hot e Cool. No SharePoint, a estimativa só diminui onde há excedente faturável.
