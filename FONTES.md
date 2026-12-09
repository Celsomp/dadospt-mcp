# Fontes de dados e condições de uso

Levantamento feito em dezembro de 2026. As condições podem mudar, por isso confirma-as no site de cada fonte antes de usar o servidor comercialmente.

## Incluídas na v0.1

| Fonte | O que dá | Chave de API | Condições de uso | Uso comercial |
|---|---|---|---|---|
| **Validações locais** (NIF, IBAN, telefone, feriados) | Cálculo feito no próprio servidor, sem rede | Não | Código próprio (MIT) | ✅ Sim |
| **GeoAPI.pt** — `json.geoapi.pt` | Códigos postais, moradas por GPS, municípios, freguesias, distritos | Não (há plano Premium com chave) | Descreve os dados como gratuitos, sem termos formais. Os dados vêm da DGT (CAOP), CTT, INE e Copernicus, e os termos dessas fontes também se aplicam. Limites de pedidos não publicados. | ⚠️ Provável, mas confirma com o autor (e considera o plano Premium para produção) |
| **IPMA** — `api.ipma.pt/open-data` | Previsão a 5 dias, avisos, sismos, UV | Não | Pede um email para webmaster@ipma.pt a descrever o uso. Uso gratuito para fins pessoais ou públicos **desde que não seja com fins lucrativos**. Citar sempre o IPMA. | ❌ Não sem autorização. Pede-a ao IPMA antes de vender a clientes |
| **INE** — `ine.pt/ine/json_indicador/pindica.jsp` | Indicadores estatísticos (população, censos, economia, habitação…) | Não | Dados públicos. Citar o INE como fonte. | ✅ Com atribuição |
| **Banco Central Europeu** — `data-api.ecb.europa.eu` | Euribor (1, 3, 6 e 12 meses), médias mensais | Não | Reutilização livre com indicação da fonte (política de reutilização do BCE) | ✅ Com atribuição |
| **VIES** (Comissão Europeia) | Validação de números de IVA europeus, nome e morada registados | Não | Serviço público gratuito. Uso massivo pode ser limitado; os dados vêm das autoridades fiscais nacionais. | ✅ Para validação pontual |
| **dados.gov.pt** — `dados.gov.pt/api/1` | Pesquisa no catálogo de dados abertos do Estado | Não para leitura (só para escrita) | Cada conjunto de dados tem a sua própria licença (devolvida pela ferramenta) | ✅ Depende da licença de cada conjunto |

## Para versões futuras

| Fonte | Interesse | Notas |
|---|---|---|
| **Banco de Portugal — BPstat** (`bpstat.bportugal.pt/data/v1`) | Taxas de juro de crédito habitação em Portugal, inflação, câmbios | API aberta em JSON-stat. Precisa de mapear domínios, datasets e séries. |
| **Parlamento** (dados abertos em JSON) | Deputados, iniciativas, votações | Ficheiros grandes por legislatura. Há uma API não oficial já organizada: api.votoaberto.org |
| **Portal BASE** (contratos públicos) | Contratos e ajustes diretos por entidade, setor ou CPV | Útil para B2B. Verificar se há API estável ou só exportações. |
| **Diário da República** (dre.pt) | Pesquisa de legislação | Não há API pública oficial simples. |
| **DGEG** | Preços de combustíveis por posto | Dados **só para uso não comercial**. |
| **SNS** | Tempos de espera nas urgências | Portal de transparência do SNS (dados abertos). |
| **MOBI.E** | Postos de carregamento elétrico | Dados abertos de mobilidade elétrica. |
| **Registo Comercial / certidão permanente** | Dados de empresas | Pago, sem API pública aberta. Não incluir. |

## Regras gerais

- Cita sempre a fonte nas respostas do agente (as ferramentas devolvem o campo `fonte`).
- Não guardes nem revendas os dados em bruto. O servidor só consulta quando é preciso.
- O projeto é independente e não tem ligação oficial a nenhuma destas entidades.
