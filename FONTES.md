# Fontes de dados e condições de uso

Levantamento feito em dezembro de 2026. As condições podem mudar, por isso confirma-as no site de cada fonte antes de usar o servidor comercialmente.

## Incluídas (v0.4)

| Fonte | O que dá | Chave de API | Condições de uso | Uso comercial |
|---|---|---|---|---|
| **Validações locais** (NIF, IBAN, telefone, feriados) | Cálculo feito no próprio servidor, sem rede | Não | Código próprio (MIT) | ✅ Sim |
| **GeoAPI.pt** — `json.geoapi.pt` | Códigos postais, moradas por GPS, municípios, freguesias, distritos | Não (há plano Premium com chave) | Descreve os dados como gratuitos, sem termos formais. Os dados vêm da DGT (CAOP), CTT, INE e Copernicus, e os termos dessas fontes também se aplicam. Limites de pedidos não publicados. | ⚠️ Provável, mas confirma com o autor (e considera o plano Premium para produção) |
| **IPMA** — `api.ipma.pt/open-data` | Previsão a 5 dias, avisos, observações das estações, UV, estado do mar, risco de incêndio, sismos | Não | Pede um email para webmaster@ipma.pt a descrever o uso. Uso gratuito para fins pessoais ou públicos **desde que não seja com fins lucrativos**. Citar sempre o IPMA. | ❌ Não sem autorização. Pede-a ao IPMA antes de vender a clientes |
| **INE** — `ine.pt/ine/json_indicador/pindica.jsp` | Indicadores estatísticos (população, censos, economia, habitação…) | Não | Dados públicos. Citar o INE como fonte. | ✅ Com atribuição |
| **Banco Central Europeu** — `data-api.ecb.europa.eu` | Euribor (1, 3, 6 e 12 meses), câmbios de referência diários, inflação IHPC de Portugal | Não | Reutilização livre com indicação da fonte (política de reutilização do BCE) | ✅ Com atribuição |
| **Eurostat** — `ec.europa.eu/eurostat/api` | Desemprego, PIB, preços da habitação, dívida pública, salário mínimo, turismo, população; acesso a qualquer conjunto | Não | Reutilização livre com indicação da fonte (política de direitos de autor do Eurostat) | ✅ Com atribuição |
| **VIES** (Comissão Europeia) | Validação de números de IVA europeus, nome e morada registados | Não | Serviço público gratuito. Uso massivo pode ser limitado; os dados vêm das autoridades fiscais nacionais. | ✅ Para validação pontual |
| **Banco de Portugal — BPstat** — `bpstat.bportugal.pt/data/v1` | Taxas de juro (TAEG habitação e consumo, empréstimos a empresas, depósitos) e qualquer série do BPstat por ID | Não | Dados estatísticos públicos. Citar o Banco de Portugal. | ✅ Com atribuição |
| **Parlamento** via `api.votoaberto.org` | Deputados, partidos, iniciativas e votações (legislaturas XIII a XVII) | Não | API **não oficial** e gratuita de Frederico Muñoz, construída sobre os dados abertos oficiais da Assembleia da República. Sem garantias de disponibilidade. | ✅ Dados públicos. Para produção crítica, considera ler os ficheiros oficiais diretamente |
| **DGEG — Preços dos Combustíveis Online** — `precoscombustiveis.dgeg.gov.pt/api` | Postos mais baratos por combustível, distrito, município e marca (Portugal continental) | Não | Sem termos publicados no portal. Há fontes que indicam reutilização livre com atribuição e reprodução fiel; outras indicam uso só não comercial. Contacto: precoscombustiveis@dgeg.gov.pt | ⚠️ Confirma com a DGEG antes de uso comercial |
| **Fogos.pt** — `api.fogos.pt/v2` | Incêndios e ocorrências ativas, com meios no terreno | Opcional: chave gratuita (`FOGOS_API_KEY`, header `X-API-Key`) para limites maiores | Projeto comunitário (VOST Portugal) com dados da ANEPC. Pedidos anónimos têm limite (erro 429). Para obter chave, os termos exigem declarar que não há vantagem monetária, direta ou indireta. | ❌ Não comercial. Para clientes pagos, fala primeiro com hello@vost.pt |
| **Carris Metropolitana** — `api.carrismetropolitana.pt/v2` | Paragens, próximas partidas em tempo real e alertas (AML, 15 municípios) | Não | API aberta e open-source da própria operadora | ✅ Com atribuição |
| **Portal da Transparência do SNS** — `transparencia.sns.gov.pt/api` | Urgências (atendimentos mensais), consultas, cirurgias, medicamentos e outros conjuntos | Não | Dados abertos do Ministério da Saúde/SPMS. Citar a fonte. | ✅ Com atribuição |
| **dados.gov.pt** — `dados.gov.pt/api/1` | Pesquisa no catálogo de dados abertos do Estado | Não para leitura (só para escrita) | Cada conjunto de dados tem a sua própria licença (devolvida pela ferramenta) | ✅ Depende da licença de cada conjunto |

## Para versões futuras

| Fonte | Interesse | Notas |
|---|---|---|
| **Portal BASE** (contratos públicos) | Contratos e ajustes diretos por entidade, setor ou CPV | Adiado na v0.2: a antiga API (Swagger) foi desativada e a pesquisa interna do site não devolvia resultados em dezembro de 2026. Alternativa: os ficheiros OCDS no dados.gov.pt. |
| **Diário da República** (dre.pt) | Pesquisa de legislação | Não há API pública oficial simples. |
| **SNS — tempos de espera em tempo real** | Tempo de espera atual nas urgências | O site tempos.min-saude.pt usa relatórios Power BI embebidos, sem API pública. Na v0.3 só há atendimentos mensais. |
| **MOBI.E** | Postos de carregamento elétrico | Sem API pública aberta (só OCPI para operadores). Existe um conjunto da CML só para Lisboa. |
| **Qualidade do ar (APA — QualAr)** | Índices de qualidade do ar por estação | Sem API pública documentada; o portal QualAr só tem consulta e descargas manuais. |
| **Registo Comercial / certidão permanente** | Dados de empresas | Pago, sem API pública aberta. Não incluir. |

## Regras gerais

- Cita sempre a fonte nas respostas do agente (as ferramentas devolvem o campo `fonte`).
- Não guardes nem revendas os dados em bruto. O servidor só consulta quando é preciso.
- O projeto é independente e não tem ligação oficial a nenhuma destas entidades.
