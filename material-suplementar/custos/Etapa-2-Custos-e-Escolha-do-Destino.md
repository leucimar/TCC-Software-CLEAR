# Estimativa de custos e critérios de escolha para Azure Files e SharePoint

**DOC-20261120-C2-01 [#C2] [#C3] [#M5]** · Consulta em **20/11/2026**  
**Estado:** pesquisa documental conferida e estimativas reproduzíveis. Cenários e quadro de decisão aprovados pelo autor em 20/11/2026. A camada Hot foi acrescentada a pedido do autor. A comparação de vínculos será incorporada após o C1.

## C2 — premissas

Três cenários ilustrativos com **25 usuários**, mantidos constantes para mostrar o efeito do volume. O cenário pequeno arredonda o acervo simulado para 100 GiB. Os outros dois representam crescimento hipotético. Os números não descrevem o uso, as licenças ou o contrato de nenhuma empresa. O horizonte é um mês típico de operação com volume médio constante, sem carga de migração inicial.

| Cenário | Dados ativos | Usuários | Escritas SMB | Leituras SMB | Outras operações SMB | Saída mensal para a Internet |
|---|---:|---:|---:|---:|---:|---:|
| S1 | 100 GiB | 25 | 100.000 | 200.000 | 100.000 | 30 GB |
| S2 | 1.536 GiB (1,5 TiB) | 25 | 300.000 | 600.000 | 300.000 | 150 GB |
| S3 | 3.072 GiB (3 TiB) | 25 | 1.000.000 | 2.000.000 | 1.000.000 | 400 GB |

- **Azure Files:** compartilhamento clássico **SMB/HDD, Transaction Optimized, LRS, pagamento por uso, Brazil South**. O catálogo de varejo identifica os medidores em `Files v2 / Standard LRS`. As operações são transações faturáveis hipotéticas, não cliques ou arquivos. No cenário direto, listagem de diretório SMB entra na categoria de leitura. A categoria separada de listagens FileREST só entra na variante híbrida. Para o tráfego, foi adotada a rede global premium da Microsoft, com os primeiros 100 GB mensais disponíveis para este cenário e o excedente pela tarifa da América do Sul.
- **SharePoint Online:** Microsoft 365 Business Basic sem Teams, plano comercial brasileiro cotado em **R$ 25,80 por usuário/mês**, com pagamento anual e sem impostos. A organização hipotética tem **1.274 GiB** compartilhados (1.024 + 25 × 10), antes do acervo e com ocupação prévia zero no cenário-base. A Microsoft define GB de capacidade do SharePoint em unidade binária. O OneDrive individual não foi contado como cota da biblioteca. As 25 licenças custam **R$ 645,00/mês**, equivalentes a **R$ 7.740,00/ano** no preço de referência.
- **Excedente do SharePoint:** serviço **Microsoft 365 SharePoint Storage** pago por uso, com tarifa publicada de **US$ 0,20 por GB binário/mês**. A fonte de configuração o descreve em disponibilidade de prévia pública para locatários comerciais. O cálculo pressupõe disponibilidade e faturamento habilitado no locatário. Um add-on contratado por outro canal pode ter tarifa diferente e exige cotação própria.
- **Moeda e unidade:** valores em reais antes de impostos. Os medidores Azure de armazenamento, operações e File Sync vieram diretamente da API em BRL, preços de referência sujeitos ao contrato e ao câmbio. Para a cobrança de excedente do SharePoint e a saída Azure publicada em USD, foi aplicada a PTAX de venda de **R$ 5,8889/US$**, de **19/11/2026**, última cotação retornada no intervalo consultado. GiB corresponde a 2^30 bytes. A banda segue a unidade GB da tabela de largura de banda do Azure. O mês é modelado com uso constante.
- **O que a tabela cobre:** cobrança recorrente direta de armazenamento, operações, tráfego modelado e licenças do serviço. O cenário-base assume zero snapshots adicionais e zero overhead de versões, lixeira e retenção. Backup, migração inicial, VPN, endpoints privados, servidor local, administração, suporte, impostos e descontos contratuais ficam fora. As soluções oferecem recursos diferentes. A comparação não equivale a custo total de propriedade.

## Tarifas usadas e origem

| Componente | Preço pesquisado | Aplicação |
|---|---:|---|
| Azure Files — LRS Data Stored | R$ 0,439476/GiB·mês | Dados ativos e, na variante híbrida, uso diferencial de snapshots. O medidor da API escreve GB/Month. A documentação de faturamento define o consumo em GiB. |
| Azure Files — LRS Write Operations | R$ 0,080638/10.000 | Escritas. |
| Azure Files — Read Operations | R$ 0,008064/10.000 | Leituras, incluindo listagem via SMB. |
| Azure Files — Protocol Operations | R$ 0,008064/10.000 | Outras operações. |
| Azure Files — List Operations | R$ 0,080638/10.000 | Listagens FileREST, usadas na variante híbrida. |
| Azure — saída Internet via rede premium | US$ 0,181/GB excedente | Nesta faixa, saída da América do Sul após os 100 GB gratuitos. Convertido para R$ 1,0658909/GB. |
| Azure File Sync | R$ 0 para primeiro servidor e R$ 53,7585/mês por adicional | Mesmo Storage Sync Service, sem desconto de elegibilidade no cenário. |
| Business Basic sem Teams | R$ 25,80/usuário·mês | Valor mensal equivalente em contratação anual. |
| Microsoft 365 SharePoint Storage | US$ 0,20/GiB·mês excedente | R$ 1,17778/GiB·mês na taxa de referência. |

**Evidência das tarifas:** [Resposta da API Azure Files BRL](azure_files_brl.json), [resposta Azure File Sync BRL](azure_file_sync_brl.json), [PTAX](bcb_ptax.json) e [URLs das consultas](consultas.json). A API pública de varejo foi usada para capturar os medidores do Azure de forma reproduzível. Os mesmos parâmetros podem ser informados na [Calculadora de Preços do Azure](https://azure.microsoft.com/pt-br/pricing/calculator/) para uma segunda conferência. O cálculo em si foi executado a partir dos registros arquivados.

## Resultados mensais estimados

| Cenário | Azure armazenamento | Azure operações | Azure saída | Azure total direto | SharePoint acima da cota | SharePoint incremental¹ | SharePoint contratação nova² |
|---|---:|---:|---:|---:|---:|---:|---:|
| S1 — 100 GiB | R$ 43,95 | R$ 1,05 | R$ 0,00 | **R$ 45,00** | 0 GiB | **R$ 0,00** | **R$ 645,00** |
| S2 — 1.536 GiB | R$ 675,04 | R$ 3,14 | R$ 53,29 | **R$ 731,47** | 262 GiB | **R$ 308,58** | **R$ 953,58** |
| S3 — 3.072 GiB | R$ 1.350,07 | R$ 10,48 | R$ 319,77 | **R$ 1.680,32** | 1.798 GiB | **R$ 2.117,65** | **R$ 2.762,65** |

¹ O SharePoint incremental pressupõe licenças já pagas e cota inicialmente desocupada. A despesa do armazenamento excedente no cenário-base é de US$ 0,00, US$ 52,40 e US$ 359,60 por mês, respectivamente.  
² A contratação nova acrescenta R$ 645,00/mês ao excedente. Os valores são equivalentes mensais de um compromisso anual. Os totais foram arredondados após somar as parcelas sem arredondamento intermediário.

**Cálculo Azure:** custo de armazenamento = GiB médios × tarifa. Operações = soma das quantidades por classe divididas por 10.000 e multiplicadas pelos medidores respectivos. Saída = máximo entre zero e GB de saída menos a franquia disponível, multiplicado pela tarifa convertida.  
**Cálculo SharePoint:** incremental = diferença de excedente antes e depois de carregar o acervo, multiplicada pela tarifa. Se U é o uso anterior, V é o espaço somado e Q é a cota, a diferença é `max(0, U + V − Q) − max(0, U − Q)`. Para novo contrato, soma-se a mensalidade equivalente das licenças.

O preço incremental zero de S1 depende da folga. Por exemplo, se o locatário já usa 1.200 GiB, adicionar os 100 GiB de S1 gera 26 GiB excedentes e cerca de **R$ 30,62/mês** de acréscimo. Na contratação nova ilustrativa, Azure obteve menor cobrança direta nos três volumes. Com licenças já existentes e cota inicialmente desocupada, SharePoint tem menor custo incremental em S1 e S2, com inversão em S3. As diferenças dependem do uso, do tráfego, das funcionalidades necessárias e das condições de contratação.

### Variante híbrida de S2 com Azure File Sync

Mantém o mesmo tráfego e transações base de S2, com mais 5.000 diretórios hipotéticos enumerados ao dia por 30 dias, equivalentes a 150.000 transações de listagem (**R$ 1,21**), e 5% de snapshots diferenciais médios, equivalentes a 76,8 GiB (**R$ 33,75**). No mesmo serviço de sincronização, o primeiro servidor não tem taxa de registro. O segundo tem acréscimo de referência de R$ 53,7585/mês.

| Variante | Estimativa da parcela de nuvem |
|---|---:|
| S2 sem File Sync | R$ 731,47/mês |
| S2 com um servidor registrado | **R$ 766,44/mês** |
| S2 com dois servidores registrados, mantendo mesmas premissas de uso | **R$ 820,19/mês** |

A hipótese é ilustrativa. O uso efetivo de snapshots, consultas e tráfego depende de alterações no servidor e da utilização do cache. A parcela de nuvem não inclui a máquina Windows Server, suas licenças e operação. A Microsoft informa desconto de registro para configurações elegíveis com Software Assurance, Azure Arc e agente compatível. A variante não aplica esse desconto. O HDD provisionado v2 é uma alternativa recomendada pela Microsoft para muitos casos de File Sync, mas não foi incluído nesta tabela, que mantém o mesmo modelo de cobrança para isolar a variante híbrida.

## Comparação adicional com Hot LRS

O autor aprovou os três cenários originais e o quadro de decisão em 20/11/2026 e solicitou acrescentar a camada Hot, mantendo volumes, operações e tráfego iguais. A comparação abaixo é para Azure Files clássico HDD, LRS, Brazil South. A camada Hot cobra metadados separadamente. Foi adotado **1% do volume de dados** como premissa ilustrativa, sem medição do acervo. O custo adicional por GiB de metadados é R$ 0,250515/mês.

| Volume | Hot: dados | Hot: metadados | Hot: operações | Saída | Hot: total | Transaction Optimized: total |
|---|---:|---:|---:|---:|---:|---:|
| 100 GiB | R$ 26,29 | R$ 0,25 | R$ 6,07 | R$ 0,00 | **R$ 32,60** | R$ 45,00 |
| 1,5 TiB | R$ 403,78 | R$ 3,85 | R$ 18,20 | R$ 53,29 | **R$ 479,12** | R$ 731,47 |
| 3 TiB | R$ 807,56 | R$ 7,70 | R$ 60,66 | R$ 319,77 | **R$ 1.195,69** | R$ 1.680,32 |

As tarifas Hot consultadas na [API Azure](azure_files_hot_brl.json) foram R$ 0,262879/GiB·mês para dados, R$ 0,489202 por 10.000 escritas ou listagens FileREST e R$ 0,039136 por 10.000 leituras ou outras operações. A [URL da consulta](consulta_hot.txt) e o [cálculo reproduzível](calcular_cenarios.py) estão arquivados. Totais calculados antes de arredondar parcelas.

**Interpretação.** Nas três cargas modeladas, o menor custo de capacidade com Hot superou o custo maior de transações. Isso não garante menor custo com outra atividade. A carga de gravações da migração inicial, excluída dos cenários recorrentes, pode favorecer Transaction Optimized. A recomendação final depende da medição das transações e dos metadados em uso. Entre os destinos, com licenças existentes e cota inicialmente livre, o SharePoint continua com custo incremental menor em S1 e S2. Em S3, Azure Hot tem o menor custo direto estimado entre as opções tabeladas. [Faturamento e escolha da camada](https://learn.microsoft.com/en-us/azure/storage/files/understanding-billing)

**Variante híbrida S2.** Com as mesmas hipóteses de 76,8 GiB de snapshots diferenciais e 150.000 listagens adicionais, Hot estima **R$ 506,65/mês com um servidor** e **R$ 560,41/mês com dois servidores** para a parcela de nuvem. Os totais correspondentes em Transaction Optimized são R$ 766,44 e R$ 820,19.

## Comparação adicional com Cool LRS

Azure Files clássico SMB/HDD, LRS, Brazil South, com os mesmos dados, operações e tráfego externo dos cenários aprovados. Metadados estimados em 1% do volume ativo, como em Hot. A leitura de conteúdo em Cool tem cobrança de recuperação separada das transações e da saída para Internet. Como os cenários não mediram bytes lidos, foram modelados **30, 150 e 400 GiB recuperados por mês** em S1, S2 e S3. A saída à Internet continua estimada em 30, 150 e 400 GB decimais, conforme a tabela-base. Recuperação e saída são grandezas distintas e um mesmo acesso pode gerar as duas cobranças. [Faturamento do Azure Files](https://learn.microsoft.com/en-us/azure/storage/files/understanding-billing)

| Volume | Cool: dados | Metadados | Operações | Recuperação | Saída | Cool: total |
|---|---:|---:|---:|---:|---:|---:|
| 100 GiB | R$ 16,77 | R$ 0,25 | R$ 8,78 | R$ 1,61 | R$ 0,00 | **R$ 27,41** |
| 1,5 TiB | R$ 257,63 | R$ 3,85 | R$ 26,33 | R$ 8,06 | R$ 53,29 | **R$ 349,17** |
| 3 TiB | R$ 515,26 | R$ 7,70 | R$ 87,78 | R$ 21,50 | R$ 319,77 | **R$ 952,00** |

Tarifas: R$ 0,167727/GiB·mês para dados, R$ 0,250515/GiB·mês para metadados, R$ 0,053758/GiB recuperado e, por 10.000 transações, R$ 0,69886 para escritas, R$ 0,069886 para leituras, R$ 0,039136 para outras e R$ 0,489202 para listagens FileREST. Sem listagens FileREST no cenário SMB direto. Totais calculados antes de arredondar parcelas. [Resposta da API](azure_files_cool_brl.json) · [Consulta](consulta_cool.txt) · [Cálculo](estimativas_c2.json)

Cool teve a menor cobrança entre as três camadas do Azure nas cargas modeladas. Se apenas o volume recuperado mudar, mantendo operações, metadados e saída iguais, o custo Cool iguala o Hot perto de 126,56 GiB/mês em S1, 2.567,41 GiB/mês em S2 e 4.933,05 GiB/mês em S3. Essa sensibilidade isola a recuperação. Na prática, leituras e transações podem crescer juntas. Com licenças existentes e cota desocupada, o SharePoint ainda tem menor custo incremental em S1 e S2. Em S3, Cool tem o menor custo direto das opções tabeladas.

Na variante híbrida S2, com 76,8 GiB de snapshots diferenciais e 150.000 listagens adicionais, Cool estima **R$ 369,39/mês com um servidor** e **R$ 423,15/mês com dois** para a parcela de nuvem. A recuperação mensal foi mantida em 150 GiB para isolar o efeito dos componentes incluídos, sem estimar a frequência de recargas do cache.

## C3 — síntese para decisão

| Necessidade | Destino favorecido sob a condição indicada | O que conferir |
|---|---|---|
| Aplicação legada que acessa arquivos por SMB, UNC ou unidade mapeada | **Azure Files SMB**, se a aplicação exigir semântica de compartilhamento de arquivos. | Autenticação, mapeamento, conectividade, permissões e compatibilidade da aplicação no destino. |
| Equipe com coautoria de documentos e histórico acessível na biblioteca | **SharePoint Online**, se as necessidades forem de colaboração e gestão documental. | Aplicativos licenciados, governança de versões e retenção, cota livre e permissões da biblioteca. |
| Manter acesso local com cópia sincronizada para a nuvem | **Azure Files com Azure File Sync**, quando manter o servidor local fizer parte da arquitetura. | Custo de operar o servidor, cache local, recargas, operações, snapshots e tráfego. |
| Arquivos pouco acessados e retenção de longo prazo | **Escolha condicionada ao padrão de acesso.** Avaliar a camada Cool do Azure Files ou uma política de arquivamento no ecossistema SharePoint conforme a necessidade de acesso ativo. | Preços de leitura, recuperação e reativação aplicáveis, além de prazo de retenção e frequência de acesso. Fora dos totais do cenário ativo. |

**Eficiência de armazenamento.** No Azure Files sob demanda, o armazenamento faturável considera o tamanho lógico ativo, snapshots diferenciais e compartilhamentos retidos após soft delete. A camada escolhida define o equilíbrio entre armazenar, operar e recuperar dados. No SharePoint, versões, lixeira e retenção podem consumir capacidade da organização, diminuindo a folga para novos documentos. Como sensibilidade, se S2 gerar mais 10% do volume em versões faturáveis no SharePoint, o excedente cresce 153,6 GiB e a estimativa aumenta cerca de **R$ 180,91/mês**. Os 10% são uma premissa, sem medição no acervo.

**Impacto do CLEAR.** As 265 cópias excedentes do acervo simulado representam 185.021.973 bytes (~176,45 MiB). Se esse volume deixasse de ser armazenado durante um mês inteiro, a economia estritamente de capacidade seria de aproximadamente **R$ 0,08 no Azure**, ou **R$ 0,20 no SharePoint se todo esse volume estiver acima da cota**. Abaixo da cota, o efeito direto na cobrança de armazenamento SharePoint seria zero. O valor é uma sensibilidade calculada com tarifas do cenário e não representa exclusão, economia realizada ou efeito esperado no acervo empresarial. O total de candidatos à quarentena não é convertido em economia.

**Vínculos entre planilhas.** A linha que compara comportamento de vínculos por destino será preenchida com a evidência de C1. As estimativas acima são independentes dessa execução.

## Fontes oficiais e reprodução

- Azure Files, classes e custos de operações, tamanho lógico/diferencial e File Sync: [Preços do Azure Files](https://azure.microsoft.com/en-us/pricing/details/storage/files/) e [Faturamento do Azure Files](https://learn.microsoft.com/en-au/azure/storage/files/understanding-billing). Para recuperar os mesmos medidores, veja a [documentação da API de preços](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices).
- Tráfego de saída: [Preços de largura de banda do Azure](https://azure.microsoft.com/pt-br/pricing/details/bandwidth/). Referência cambial de 19/11/2026: [série PTAX do Banco Central](https://dadosabertos.bcb.gov.br/pt_BR/dataset/dolar-americano-usd-todos-os-boletins-diarios).
- Licença, recursos e cota: [Planos SharePoint/Microsoft 365 no Brasil](https://www.microsoft.com/pt-br/microsoft-365/sharepoint/sharepoint-business-plans-and-pricing) e [limites do SharePoint](https://learn.microsoft.com/pt-br/office365/servicedescriptions/sharepoint-online-service-description/sharepoint-online-limits).
- Excedente e versão comercial: [Preço de consumo do Microsoft 365](https://learn.microsoft.com/en-au/microsoft-365/documentprocessing/syntex-pay-as-you-go-services?view=o365-worldwide) e [capacidade adicional e disponibilidade](https://learn.microsoft.com/en-us/microsoft-365/commerce/add-storage-space?view=o365-worldwide).
- Consumo por versões e decisão por arquitetura: [planejamento de versões](https://learn.microsoft.com/en-us/sharepoint/plan-version-storage), [planejamento de armazenamento do SharePoint](https://learn.microsoft.com/en-us/sharepoint/sharepoint-storage-planning) e [autenticação SMB do Azure Files](https://learn.microsoft.com/azure/storage/files/storage-files-active-directory-overview).
- [Script de cálculo](calcular_cenarios.py) e [resultados calculados em JSON](estimativas_c2.json). Executar com Python 3 na pasta das respostas arquivadas. Os resultados derivam de preços documentados e premissas hipotéticas. Não foi contratado ou habilitado serviço para produzi-los.
