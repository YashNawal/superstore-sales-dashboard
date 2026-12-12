let
    Source = Csv.Document(
        File.Contents("data/superstore_sales.csv"),
        [Delimiter=",", Columns=19, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"Order ID", type text},
        {"Order Date", type date},
        {"Ship Date", type date},
        {"Ship Mode", type text},
        {"Customer ID", type text},
        {"Customer Name", type text},
        {"Segment", type text},
        {"Country", type text},
        {"City", type text},
        {"State", type text},
        {"Region", type text},
        {"Product ID", type text},
        {"Category", type text},
        {"Sub-Category", type text},
        {"Product Name", type text},
        {"Sales", type number},
        {"Quantity", Int64.Type},
        {"Discount", Percentage.Type},
        {"Profit", type number}
    }),
    AddedShippingDays = Table.AddColumn(ChangedTypes, "Shipping Days", each Duration.Days([Ship Date] - [Order Date]), Int64.Type),
    AddedProfitFlag = Table.AddColumn(AddedShippingDays, "Is Profitable", each if [Profit] > 0 then "Profitable" else "Loss", type text)
in
    AddedProfitFlag
