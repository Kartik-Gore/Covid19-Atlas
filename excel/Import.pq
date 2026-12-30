(SamplePath as text) as table =>
let
    Source = Csv.Document(File.Contents(SamplePath),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Header = Table.PromoteHeaders(Source),
    Clean = Table.TransformColumns(Header, {{"country", each Text.Trim(Text.Clean(_)), type text}}),
    Typed = Table.TransformColumnTypes(Clean,{{"date",type date},{"row_id",Int64.Type},{"new_cases",Int64.Type},{"new_deaths",Int64.Type},{"hosp_patients",Int64.Type}},"en-US")
in Typed
