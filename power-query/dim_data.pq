// Consulta: dim_data — calendário de 01/01/2026 a 30/06/2026 (181 dias)
// Depois de carregar: Modelagem > Marcar como tabela de datas > coluna "data".
// Classifique nome_mes por "mes" e ano_mes por ele mesmo (já vem ordenável).
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\dim_data.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"data", type date},
        {"ano", Int64.Type},
        {"mes", Int64.Type},
        {"nome_mes", type text},
        {"ano_mes", type text},
        {"trimestre", type text},
        {"dia", Int64.Type},
        {"dia_semana", type text},
        {"fim_de_semana", type text}
    }, "en-US")
in
    Tipos
